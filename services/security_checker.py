import ast

# Define forbidden modules and functions for security sandboxing
FORBIDDEN_MODULES = {"subprocess", "sys", "shutil", "socket", "ctypes", "pickle"}
FORBIDDEN_FUNCTIONS = {"eval", "exec", "open", "input"}

def validate_generated_code(code_content: str) -> tuple[bool, str]:
    """
    Validates generated Python code using AST to ensure no dangerous 
    modules, imports, or built-in functions are used.
    """
    # Guard clause: Ensure code_content is actually a valid string
    if not isinstance(code_content, str) or not code_content.strip():
        return False, "Generated code is empty or not a valid string format."

    try:
        tree = ast.parse(code_content)
    except SyntaxError as e:
        return False, f"Syntax error in generated code: {e}"

    # Walk through the Abstract Syntax Tree (AST) nodes
    for node in ast.walk(tree):
        # Check for forbidden module imports (e.g., 'import subprocess')
        if isinstance(node, ast.Import):
            for alias in node.names:
                root_module = alias.name.split('.')[0]
                if root_module in FORBIDDEN_MODULES:
                    return False, f"Forbidden module import detected: '{alias.name}'"

        # Check for forbidden 'from ... import ...' statements (e.g., 'from subprocess import Popen')
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                root_module = node.module.split('.')[0]
                if root_module in FORBIDDEN_MODULES:
                    return False, f"Forbidden module import detected: 'from {node.module} import ...'"

        # Check for forbidden function calls (e.g., eval(), exec(), open())
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                func_name = node.func.id
                if func_name in FORBIDDEN_FUNCTIONS:
                    return False, f"Forbidden function call detected: '{func_name}()'"

    return True, "Code passed security validation successfully."