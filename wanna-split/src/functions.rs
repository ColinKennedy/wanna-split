//! Find every Python function in a module.

use ruff_python_ast::helpers::is_docstring_stmt;
use ruff_python_ast::visitor::{self, Visitor};
use ruff_python_ast::{Alias, Stmt, StmtFunctionDef};

/// A function with its class and enclosing function names.
#[derive(Debug)]
pub struct Function<'a> {
    /// The dotted name, such as `MyClass.run`.
    pub name: String,
    pub node: &'a StmtFunctionDef,
}

/// Get every function in `body`, including methods and nested functions.
#[must_use]
pub fn find_functions(body: &[Stmt]) -> Vec<Function<'_>> {
    let mut finder = FunctionFinder::default();
    finder.visit_body(body);

    finder.functions
}

/// Get the statements of `body` which come after its docstring, if it has one.
#[must_use]
pub fn skip_docstring(body: &[Stmt]) -> &[Stmt] {
    match body.split_first() {
        Some((first, rest)) if is_docstring_stmt(first) => rest,
        _ => body,
    }
}

/// Get the variable that an import creates. `import os.path` creates `os`.
#[must_use]
pub fn imported_name(alias: &Alias) -> &str {
    let name = alias.asname.as_ref().unwrap_or(&alias.name);

    name.split('.').next().unwrap_or_default()
}

#[derive(Default)]
struct FunctionFinder<'a> {
    parents: Vec<&'a str>,
    functions: Vec<Function<'a>>,
}

impl<'a> Visitor<'a> for FunctionFinder<'a> {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        let name = match stmt {
            Stmt::FunctionDef(node) => node.name.as_str(),
            Stmt::ClassDef(node) => node.name.as_str(),
            _ => return visitor::walk_stmt(self, stmt),
        };

        self.parents.push(name);

        if let Stmt::FunctionDef(node) = stmt {
            self.functions.push(Function {
                name: self.parents.join("."),
                node,
            });
        }

        visitor::walk_stmt(self, stmt);
        self.parents.pop();
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn nested_names_and_sibling_order_survive_function_discovery() {
        let module = r#"
class Client:
    async def fetch(self, path: str) -> str:
        """Resolve a path relative to this client."""
        def resolve(value):
            return self.root + value
        return await read(resolve(path))

    def close(self):
        self.session.close()

def resolve(path):
    return path
"#;
        let parsed = ruff_python_parser::parse_module(module).unwrap();
        let functions = find_functions(&parsed.syntax().body);
        let names: Vec<_> = functions.iter().map(|f| f.name.as_str()).collect();
        assert_eq!(
            names,
            [
                "Client.fetch",
                "Client.fetch.resolve",
                "Client.close",
                "resolve"
            ]
        );
        assert_eq!(skip_docstring(&functions[0].node.body).len(), 2);
        assert_eq!(skip_docstring(&functions[1].node.body).len(), 1);
    }
}
