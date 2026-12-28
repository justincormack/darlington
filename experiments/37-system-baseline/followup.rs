use redb::{
    Database, MultimapTableDefinition, ReadableDatabase, ReadableMultimapTable, ReadableTable,
    TableDefinition,
};
const T: TableDefinition<u64, u64> = TableDefinition::new("values");
const M: MultimapTableDefinition<u64, u64> = MultimapTableDefinition::new("groups");
fn main() -> Result<(), redb::Error> {
    let file = std::env::args().nth(1).unwrap();
    let db = Database::create(&file)?;
    for n in [3, 8193] {
        let w = db.begin_write()?;
        {
            let mut t = w.open_table(T)?;
            for i in 0..n {
                t.insert(i, i + 1)?;
            }
            let mut m = w.open_multimap_table(M)?;
            for i in 0..11 {
                m.insert(1, i)?;
            }
        }
        w.commit()?;
        let r = db.begin_read()?;
        let t = r.open_table(T)?;
        let held = t.get(1)?.unwrap();
        let mut scan = t.range((std::ops::Bound::Excluded(0), std::ops::Bound::Excluded(n)))?;
        for abort in [true, false] {
            let w = db.begin_write()?;
            {
                let mut t = w.open_table(T)?;
                t.insert(1, 999)?;
                let old = t.remove(1)?.unwrap();
                assert_eq!(old.value(), 999);
                drop(old);
                assert!(t.get(1)?.is_none());
                let mut m = w.open_multimap_table(M)?;
                assert!(m.remove(1, 4)?);
            }
            if abort {
                w.abort()?;
            } else {
                w.commit()?;
            }
            let new = db.begin_read()?;
            assert_eq!(
                new.open_table(T)?.get(1)?.map(|x| x.value()),
                if abort { Some(2) } else { None }
            );
            assert_eq!(
                new.open_multimap_table(M)?.get(1)?.count(),
                if abort { 11 } else { 10 }
            );
        }
        assert_eq!(held.value(), 2);
        for j in 0..n - 1 {
            let (x, k) = if j % 2 == 0 {
                (scan.next(), 1 + j / 2)
            } else {
                (scan.next_back(), n - 1 - j / 2)
            };
            let (key, v) = x.unwrap()?;
            assert_eq!((key.value(), v.value()), (k, k + 1));
        }
        assert!(scan.next().is_none());
    }
    drop(db);
    let db = Database::open(file)?;
    let r = db.begin_read()?;
    assert!(r.open_table(T)?.get(1)?.is_none());
    assert_eq!(r.open_multimap_table(M)?.get(1)?.count(), 10);
    Ok(())
}
