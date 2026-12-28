// Independent post-pilot challenge, including a comparator with descending order.
use redb::{Database, Key, ReadableDatabase, ReadableTable, TableDefinition, TypeName, Value};
#[derive(Debug, PartialEq)]
struct Down(u32);
impl Value for Down {
    type SelfType<'a> = Self;
    type AsBytes<'a> = [u8; 4];
    fn fixed_width() -> Option<usize> {
        Some(4)
    }
    fn from_bytes<'a>(d: &'a [u8]) -> Self
    where
        Self: 'a,
    {
        Self(u32::from_le_bytes(d.try_into().unwrap()))
    }
    fn as_bytes<'a, 'b: 'a>(v: &'a Self) -> [u8; 4]
    where
        Self: 'b,
    {
        v.0.to_le_bytes()
    }
    fn type_name() -> TypeName {
        TypeName::new("challenge37.Down")
    }
}
impl Key for Down {
    fn compare(x: &[u8], y: &[u8]) -> std::cmp::Ordering {
        Self::from_bytes(y).0.cmp(&Self::from_bytes(x).0)
    }
}
const D: TableDefinition<Down, u32> = TableDefinition::new("descending");
const Z: TableDefinition<(), u32> = TableDefinition::new("zero");
const V: TableDefinition<&str, u32> = TableDefinition::new("var");
fn main() -> Result<(), redb::Error> {
    let path = std::env::args().nth(1).unwrap();
    if !std::path::Path::new(&path).exists() {
        let db = Database::create(&path)?;
        let w = db.begin_write()?;
        {
            let mut d = w.open_table(D)?;
            let mut z = w.open_table(Z)?;
            let mut v = w.open_table(V)?;
            for i in 0..4099 {
                let x = (i * 31) % 4099;
                d.insert(Down(x * 2), x)?;
                v.insert(format!("prefix/{x}").as_str(), x)?;
            }
            z.insert((), 1)?;
            assert_eq!(z.insert((), 2)?.unwrap().value(), 1);
        }
        w.commit()?;
    }
    let db = Database::open(&path)?;
    let r = db.begin_read()?;
    let d = r.open_table(D)?;
    let v = r.open_table(V)?;
    assert_eq!(r.open_table(Z)?.get(())?.unwrap().value(), 2);
    for i in 0..4100 {
        assert_eq!(
            d.get(Down(i * 2))?.map(|x| x.value()),
            (i < 4099).then_some(i)
        );
        assert!(d.get(Down(i * 2 + 1))?.is_none());
        assert_eq!(
            v.get(format!("prefix/{i}").as_str())?.map(|x| x.value()),
            (i < 4099).then_some(i)
        );
    }
    let mut it = d.range(Down(8000)..Down(2))?;
    for j in 0..3999 {
        let (row, k) = if j % 2 == 0 {
            (it.next(), 4000 - j / 2)
        } else {
            (it.next_back(), 2 + j / 2)
        };
        let (a, b) = row.unwrap()?;
        assert_eq!((a.value(), b.value()), (Down(k * 2), k));
    }
    assert!(it.next().is_none());
    Ok(())
}
