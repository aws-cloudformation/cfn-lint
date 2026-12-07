//! Native acceleration for cfn-lint.
//!
//! This module is required: cfn-lint has no pure-Python fallback, so a source
//! install needs a Rust toolchain and wheels bundle the compiled module.

use pyo3::prelude::*;

/// Build identity, reported by `cfn-lint --info` so a user can tell whether
/// the native path is actually in use.
#[pyfunction]
fn build_info() -> (&'static str, &'static str) {
    (env!("CARGO_PKG_VERSION"), "abi3-py311")
}

#[pymodule]
fn _cfn_lint_rs(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(build_info, m)?)?;
    Ok(())
}
