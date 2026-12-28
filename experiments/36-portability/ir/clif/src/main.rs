// Thin CLIF reader and ELF writer for experiment 36. Input is trusted.
use cranelift_codegen::{
    ir::{ExternalName, UserExternalName},
    isa,
    settings::{self, Configurable},
};
use cranelift_module::{Linkage, Module, default_libcall_names};
use cranelift_object::{ObjectBuilder, ObjectModule};
use std::{collections::HashMap, env, error::Error, fs};

fn main() -> Result<(), Box<dyn Error>> {
    let args = env::args().collect::<Vec<_>>();
    let [_, arch, opt, input, output] = args.as_slice() else {
        return Err(
            "usage: clif36 {x86_64|aarch64} {speed|none|speed_and_size} in.clif out.o".into(),
        );
    };
    if !matches!(arch.as_str(), "x86_64" | "aarch64") {
        return Err("unsupported target".into());
    }
    let triple = format!("{arch}-unknown-linux-gnu").parse().unwrap();
    let mut flags = settings::builder();
    flags.set("opt_level", opt)?;
    flags.set("enable_verifier", "true")?;
    let isa = isa::lookup(triple)?.finish(settings::Flags::new(flags))?;
    let mut module = ObjectModule::new(ObjectBuilder::new(isa, "clif36", default_libcall_names())?);
    let funcs = cranelift_reader::parse_functions(&fs::read_to_string(input)?)?;
    if funcs.is_empty() {
        return Err("empty module".into());
    }

    let mut symbols = HashMap::new();
    for f in &funcs {
        let key = f.name.to_string();
        let name = key.strip_prefix('%').ok_or("use %name for definitions")?;
        if f.signature.call_conv != module.isa().default_call_conv() {
            return Err(format!("{key}: specify system_v").into());
        }
        let id = module.declare_function(name, Linkage::Export, &f.signature)?;
        if symbols.insert(key, (id, f.signature.clone())).is_some() {
            return Err("duplicate function".into());
        }
    }
    for mut f in funcs {
        let id = symbols[&f.name.to_string()].0;
        // Map reader testcase names to module function IDs in namespace zero.
        let dfg = &mut f.stencil.dfg;
        for ext in dfg.ext_funcs.values_mut() {
            let ExternalName::TestCase(label) = &ext.name else {
                return Err("use %name for callees".into());
            };
            let (target, sig) = symbols
                .get(&label.to_string())
                .ok_or_else(|| format!("unknown {label}"))?;
            if &dfg.signatures[ext.signature] != sig {
                return Err(format!("signature mismatch calling {label}").into());
            }
            let name = UserExternalName::new(0, target.as_u32());
            ext.name = ExternalName::user(f.params.ensure_user_func_name(name));
        }
        let mut ctx = module.make_context();
        ctx.func = f;
        module.define_function(id, &mut ctx)?;
    }
    fs::write(output, module.finish().emit()?)?;
    Ok(())
}
