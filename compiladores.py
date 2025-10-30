from lark import Lark, Transformer, v_args, Token
from lark.exceptions import VisitError


GRAMMAR = r"""
start: programa
programa: "program" ID ";" vars? funcs* "main" body "end"

// --- Tokens ---
TYPE: "int" | "float" | "bool" | "string"

GT   : ">"
LT   : "<"
GE   : ">="
LE   : "<="
EQ   : "=="
NEQ  : "!="
PLUS : "+"
MINUS: "-"
TIMES: "*"
DIV  : "/"
ID          : /(?!int\b|float\b|bool\b|string\b)[A-Za-z][A-Za-z0-9_]*/
INT     : /[0-9]+/
FLOAT   : /[0-9]+\.[0-9]+/
STRING  : /"[^"\n]*"|'[^'\n]*'/

// ---- Vars: 1 o + declaraciones ----
vars: "var" var_decl+
var_decl: id_list ":" TYPE ";"
id_list: ID ("," ID)*

// --- Funcs: 1 o + funciones ---
funcs: "void" ID "(" params? ")" "[" vars? body "]" ";"
params: param ("," param)*
param: ID ":" TYPE

// ---- Body: bloque con 1 o + statements ----
body: "{" statement* "}"

statement: assign | print | condition | cycle | f_call

assign: ID "=" expresion ";"

condition: "if" "(" expresion ")" body else_part? ";"
else_part: "else" body

cycle: "while" "(" expresion ")" "do" body ";"

f_call: ID "(" params_call? ")" ";"
params_call: expresion ("," expresion)*

print: "print" "(" items ")" ";"
items: item ("," item)*
item: expresion |  STRING

expresion: expr (logic_operador expr)*
logic_operador: GT | LT | GE | LE | EQ | NEQ

expr: term ((PLUS|MINUS) term)*

term: factor (TIMES factor | DIV factor)*

factor: "(" expresion ")" -> group
      | sign? atom -> signed

sign: PLUS | MINUS
atom: ID | CTE

CTE: INT | FLOAT

%import common.WS
%ignore WS
COMMENT: /\/\/[^\n]*/
%ignore COMMENT
"""

from lark import Transformer, v_args, Token

class MiniRunner(Transformer):
    def __init__(self):
        self.env   = {}   
        self.func_table = {}   
        self.out   = []   

    def _flatten(self, xs):
        for x in xs:
            if isinstance(x, list):
                yield from self._flatten(x)
            elif not isinstance(x, Token):
                yield x

    def _fmt(self, x):
        if isinstance(x, bool):
            return "1" if x else "0"
        if isinstance(x, float) and x.is_integer():
            return str(int(x))
        return str(x)

    # -------- TOKENS --------
    def ID(self, t: Token):          return t.value
    def INT(self, t: Token):     return int(t.value)     
    def FLOAT(self, t: Token):   return float(t.value)   
    def TYPE(self, t: Token):        return str(t)
    def STRING(self, t: Token):
        s = t.value
        return s[1:-1] if len(s) >= 2 else s

    def id_list(self, items):
        return [str(x) for x in items if not isinstance(x, Token)]

    @v_args(inline=True)
    def var_decl(self, names, typ):
        default = 0.0 if typ == "float" else 0
        for n in names:
            self.env.setdefault(n, default)
        return None

    def params(self, items):
        return items

    def param(self, items):
        return (str(items[0]), str(items[1]))

    def funcs(self, items):
        name   = None
        params = []
        body   = None
        for it in items:
            if isinstance(it, str) and name is None:
                name = it
            elif isinstance(it, list) and it and isinstance(it[0], tuple):
                params = it
            else:
                body = it
        self.func_table[name] = {"params": params, "body": body}
        return None

    @v_args(inline=True)
    def sign(self, t):
        return 1 if t.type == 'PLUS' else -1

    def expr(self, items):
        val = items[0]
        i = 1
        while i < len(items):
            op  = items[i].type if isinstance(items[i], Token) else items[i]
            rhs = items[i+1]
            if op == 'PLUS':
                val += rhs
            else:
                val -= rhs
            i += 2
        return val

    def term(self, items):
        val = items[0]
        i = 1
        while i < len(items):
            op  = items[i].type if isinstance(items[i], Token) else items[i]
            rhs = items[i+1]
            if op == 'TIMES':
                val *= rhs
            else:  
                if rhs == 0:
                    raise ZeroDivisionError("Division by zero")
                val /= rhs
            i += 2
        return val

    @v_args(inline=True)
    def group(self, x): return x

    @v_args(inline=True)
    def signed(self, *args):
        if len(args) == 1:
            v = args[0]
            if isinstance(v, str):
                v = self.env.get(v, 0)
            return v
        s, v = args
        if isinstance(v, str):
            v = self.env.get(v, 0)
        return s * v

    def atom(self, items):
        x = items[0]

        if isinstance(x, (int, float)):
            return x

        if isinstance(x, str):
            try:
                return int(x)
            except ValueError:
                try:
                    return float(x)
                except ValueError:
                    if x not in self.env:
                        raise NameError(f"Undefined variable '{x}'")
                    return self.env[x]

        return x

    # -------- Comparaciones --------
    @v_args(inline=True)
    def logic_operador(self, tok: Token):
        return tok.type

    def expresion(self, items):
        val = items[0]
        i = 1
        while i < len(items):
            op  = items[i]
            rhs = items[i+1]
            if op == 'GT':   val = (val >  rhs)
            elif op == 'LT': val = (val <  rhs)
            elif op == 'GE': val = (val >= rhs)
            elif op == 'LE': val = (val <= rhs)
            elif op == 'EQ': val = (val == rhs)
            elif op == 'NEQ':val = (val != rhs)
            i += 2
        return val

    @v_args(inline=True)
    def assign(self, name, value):
        if isinstance(value, str):
            value = self.env.get(value, 0)
        self.env[name] = value
        return None

    def item(self, items):
        return items[0]

    def items(self, items):
        return [x for x in self._flatten(items)]

    def print(self, children):
        parts = []
        for ch in children:
            if isinstance(ch, list):
                parts.extend(ch)
            elif not isinstance(ch, Token):
                parts.append(ch)
        s = "".join(self._fmt(x) for x in parts)
        self.out.append(s)
        return None

    def condition(self, items):  
        return None
    def elsePart(self, items):
        return None
    def cycle(self, items):      
        return None
    def f_call(self, items):     
        return None


def build_parser():
    return Lark(GRAMMAR, start="start", parser="lalr", lexer="basic")

def run_source(src: str):
    parser = build_parser()
    tree = parser.parse(src)
    runner = MiniRunner()
    try:
        runner.transform(tree)
    except VisitError as e:
        raise e.orig_exc
    return "".join(runner.out), dict(runner.env)

if __name__ == "__main__":
    import sys, pathlib
    if len(sys.argv) < 2:
        print("Uso: python minilang.py archivo.min")
        sys.exit(1)
    p = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
    out, env = run_source(p)
    print(out)