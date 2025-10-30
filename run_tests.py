# run_tests.py
from compiladores import run_source

TESTS_OK = [
    (
        "Asignación + print básico",
        """
        program demo;
        var x, y : int;
        main {
          x = 10;
          y = (-x + 2) * 3;
          print("x=", x, ", y=", y, ", expr=", (x + y) / 2);
        }
        end
        """,
        "x=10, y=-24, expr=-7"
    ),
    (
        "Main vacío (debe aceptar body sin statements)",
        """
        program p;
        main {
        }
        end
        """,
        ""
    ),
    (
        "Función vacía no llamada",
        """
        program p;
        void foo() [ { } ];
        main {
        }
        end
        """,
        ""
    ),
    (
        "Función con params y vars locales (no llamada)",
        """
        program p;
        void init(a:int, b:float) [ var t:int; { } ];
        main {
        }
        end
        """,
        ""
    ),
    (
        "Llamada a función vacía (sin efectos)",
        """
        program p;
        void hello() [ { } ];
        main {
          hello();
        }
        end
        """,
        ""
    ),
    (
        "Llamada a función con parámetros (sin efectos)",
        """
        program p;
        void setXY(x:int, y:float) [ { } ];
        main {
          setXY(10, 2.5);
        }
        end
        """,
        ""
    ),
    (
        "Precedencia y paréntesis",
        """
        program p;
        var a, b : int;
        main {
          a = 2 + 3 * 4;
          b = (2 + 3) * 4;
          print("a=", a, ", b=", b);
        }
        end
        """,
        "a=14, b=20"
    ),
    (
      "Mutiples funciones",
      """
      program demo;
      var x:int;
      void foo(a:int, b:float) [ 
        var y:int;
        { y = 4+5; } 
      ];
      void bar() [
        { print("Bar"); }
      ];
      main {
      }
      end
      """,
      "Bar"
    ),
    (
        "Comparaciones impresas como 1/0",
        """
        program p;
        main {
          print("a=", 3 < 4, ", b=", 5 == 5, ", c=", 10 > 20);
        }
        end
        """,
        "a=1, b=1, c=0"
    ),
    (
        "División int/int y float formateo",
        """
        program p;
        main {
          print("a=", 7 / 2, ", b=", 6 / 3);
        }
        end
        """,
        "a=3.5, b=2"
    ),
    (
        "Concatenación de strings (múltiples items)",
        """
        program p;
        main {
          print("hola", ", ", "mundo");
        }
        end
        """,
        "hola, mundo"
    ),
]

TESTS_FAIL = [
    (
        "print() sin items (debe fallar)",
        """
        program p;
        main {
          print();
        }
        end
        """
    ),
    (
        "Falta ';' tras asignación (debe fallar)",
        """
        program p;
        var x:int;
        main {
          x = 1
          print("nunca llega");
        }
        end
        """
    ),
    (
        "Uso de variable no declarada en expresión (debe fallar con NameError)",
        """
        program p;
        var x:int;
        main {
          x = y + 1;
          print("nunca");
        }
        end
        """
    ),
    (
        "División por cero (debe fallar con ZeroDivisionError)",
        """
        program p;
        var a:int;
        main {
          a = 1 / 0;
          print("nunca");
        }
        end
        """
    ),
    (
        "Doble signo (--x) no permitido por la gramática (debe fallar)",
        """
        program p;
        var x, y:int;
        main {
          x = 10;
          y = (--x + 2) * 3;
          print("nunca");
        }
        end
        """
    ),
    (
        "String no cerrado (debe fallar)",
        """
        program p;
        main {
          print("hola);
        }
        end
        """
    ),
    (
        "Declaración var sin tipo (debe fallar)",
        """
        program p;
        var a, b;
        main {
          print("nunca");
        }
        end
        """
    ),
    (
        "Función sin ';' final (debe fallar)",
        """
        program p;
        void f() [ { } ]
        main {
          print("nunca");
        }
        end
        """
    ),
    (
        "Función sin ']' de cierre (debe fallar)",
        """
        program p;
        void f() [ { }
        main {
          print("nunca");
        }
        end
        """
    ),
    (
        "Llamada a función sin ')' (debe fallar)",
        """
        program p;
        void f() [ { } ];
        main {
          f(1, 2;
        }
        end
        """
    ),
]

def run_ok(name, src, expected_out):
    out, env = run_source(src)
    ok = (out == expected_out)
    print(f"[OK] {name}" if ok else f"[FAIL] {name} ==> got: {out!r} expected: {expected_out!r}")
    return ok

def run_fail(name, src):
    from lark.exceptions import LarkError
    try:
        run_source(src)
    except LarkError:
        print(f"[OK] {name} (falló como debía)")
        return True
    except Exception as e:
        print(f"[OK] {name} (falló con excepción distinta: {type(e).__name__})")
        return True
    else:
        print(f"[FAIL] {name} (no falló)")
        return False

if __name__ == "__main__":
    ok_pass = all(run_ok(*t) for t in TESTS_OK)
    ok_fail = all(run_fail(*t) for t in TESTS_FAIL)
    print("\nRESULT:", "ALL GOOD" if ok_pass and ok_fail else "SOME TESTS FAILED")
