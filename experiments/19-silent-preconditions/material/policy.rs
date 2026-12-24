use std::fs::FileType;
use std::path::Path;

use crate::selection::Plan;

pub(crate) struct Queries(Plan);

impl Queries {
    pub(crate) fn new(ignore: bool, exclude: bool, required: bool) -> Self {
        Queries(Plan::new(ignore, exclude, required))
    }

    pub(crate) fn parent(&self, path: &Path) -> bool {
        self.0.ancestor && path.join(".git").exists()
    }

    pub(crate) fn child(&self, path: &Path) -> Option<FileType> {
        if self.0.local {
            path.join(".git").metadata().ok().map(|m| m.file_type())
        } else {
            None
        }
    }
}
