pub(crate) struct Plan {
    pub(crate) ancestor: bool,
    pub(crate) local: bool,
}

impl Plan {
    pub(crate) fn new(ignore: bool, exclude: bool, required: bool) -> Self {
        let ancestor = required && ignore;
        let local = LOCAL;
        Plan { ancestor, local }
    }
}
