    let mut rows = ucd_parse::parse::<_, ucd_parse::UnicodeData>(&UNICODE_DIRECTORY).unwrap();
    // For a valid UCD, First and Last are adjacent. The expander clones
    // First and changes only codepoint and name. If no boundary can supply
    // a property or a case map, omit both markers of every pair.
    let boundary = |r: &ucd_parse::UnicodeData| r.is_range_start() || r.is_range_end();
    if rows.iter().filter(|r| boundary(r)).all(|r| {
        let cat = r.general_category.as_str();
        !PROPERTIES.contains(&cat) && !matches!(cat, "Nd" | "Nl" | "No")
            && r.simple_lowercase_mapping.is_none() && r.simple_uppercase_mapping.is_none()
    }) {
        rows.retain(|r| !boundary(r));
    }
    for row in ucd_parse::UnicodeDataExpander::new(rows) {
