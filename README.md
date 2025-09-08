# UCursosEvaluationToolkit
Herramientas para corregir tareas desde U-Cursos.

Funcionalidades actuales:
- Descomprimir tareas descargadas desde U-Cursos en formato .zip y orginizarlas en carpetas por sección, laboratorio y pregunta.
- Evaluar automáticamente funciones específicas en los archivos de los estudiantes, comparando sus salidas con casos de prueba predefinidos.
- Soportar márgenes de error para floats y listas de floats.
- Ejecutar programas (scripts) de las entregas.
- Mapear diferencias en nombres de funciones y archivos entre las entregas de los estudiantes y los casos de prueba.
- Soportar errores de código en las entregas de los estudiantes.
- Identificar si una función hace un raise de un error (TODO: diferenciar tipos de errores).
- Mostar si se pasaron o no los casos de prueba de cada función o programa.

## Requisitos
- Python
- Electricidad

## Uso
### Descargar y descomprimir tarea
Descargar la tarea desde U-Cursos en formato .zip, seleccionando la opción "Todas" y luego bajar hasta el final donde dice "bajar", ver imagen:

![Descarga de tarea](img/descargar_tarea.png)

Luego, descomprimir el archivo .zip utilizando ``UCursosDecompressor.py``:
```python
from UCursosDecompressor import UCursosDecompressor

zip_file = "ruta/al/archivo/laboratorio3_pregunta1.zip"

decompressor = UCursosDecompressor(
    zip_file=zip_file,
    section_folder=None,
    lab_folder='Lab3',
    question_folder='P1',
)

decompressor.extract_in_folders()
````
``UCursosDecompressor`` trabaja con la siguiente ramificación de subcarpetas (todas opcionales):
```
<carpeta_sección>/<carpeta_laboratorio>/<carpeta_pregunta>/
```
Para descomprimir buscará automáticamente el ``.zip`` (la extensión es opcional) en la subcarpeta de ``os.getcwd()`` (ubicación actual de la terminal). Si se especifica ``section_folder``, ``lab_folder`` o ``question_folder``, buscará en esas subcarpetas. Si no existen, las creará.

Una vez descomprimido, se crean dos subcarpetas (dentro de la rama de subcarpetas opcionales), ``raw`` y ``processed``:
- ``raw``: contiene un zip si la entrega del estudiante tiene más de un archivo, o el archivo directamente si sólo tiene uno.
- ``processed``: contiene los archivos descomprimidos, si la entrega del estudiante tiene más de un archivo, se descomprimen todos los archivos contenidos en el zip.

Esto no sé si sirva de mucho, pero es para tener un respaldo de los archivos originales.

### Definir la pauta y mapeos
Como ejemplo, se incluye la pauta para distintos laboratorios.

La idea es tener en ``TEST_CASES`` un diccionario con:
```
TEST_CASES = {
    'a_test_name': {
        'type': 'FUNCTION' | 'INTERACTIVE_PROGRAM',
        ´test_cases´: [
            {
                'inputs': (input1, input2, ...),  
                'expected': (expected1, expected2, ...),
            },
            {
                'inputs': (input1, input2, ...),  
                'expected': (expected1, expected2, ...),
            }
        ],
    },
    'another_test_name': {
        ...
    }
}
```
Donde:
- ``a_test_name`` es el nombre que identifica un test a evaluar, por ejemplo, el nombre de una función, pregunta o programa.
- ``type`` indica si se trata de una función (``FUNCTION``) o un programa interactivo (``INTERACTIVE_PROGRAM``), en el primer caso se evalúa si el output de la función es igual al esperado, en el segundo caso se ejecuta el programa sin comparación.
- ``test_cases`` es una lista de casos de prueba, cada uno con:
    - ``inputs``: puede ser singleton (ejemplo un ``int``) o una tupla (ejemplo ``(int, str, float)``). Internamente se transforman en arrays.
    - ``expected``: es el resultado esperado, que puede ser un valor único o una tupla de valores. Internamente se transforman en arrays.

Además, se requiere un mapeo de funciones y archivos, para casos en que los nombres en la pauta no coincidan con los nombres en las entregas de los estudiantes, por ejemplo:

```python
def map_files(file_names):
    modulo_con_funciones = None
    script_interactivo = None
    for file_name in file_names:
        if "funciones" in file_name:
            modulo_con_funciones = file_name
        elif "script" in file_name:
            script_interactivo = file_name
    return {
        'funcion_1': modulo_con_funciones,
        'funcion_2': modulo_con_funciones,
        'programa': script_interactivo,
    }

def map_functions(function_names):
    funcion_1 = None
    funcion_2 = None
    programa = None
    print("Elegir la función correcta para cada test:")
    for i, function_name in enumerate(function_names):
        print(f"Test {i + 1}: {function_name}")
    f_1 = int(input("Ingrese el número de la funcion_1:"))-1
    f_2 = int(input("Ingrese el número de la funcion_2:"))-1
    p = int(input("Ingrese el número del programa:"))-1
    funcion_1 = function_names[f_1]
    funcion_2 = function_names[f_2]
    programa = function_names[p]
    return {
        'funcion_1': funcion_1,
        'funcion_2': funcion_2,
        'programa': programa,
    }
```
Las funciones de mapeo reciben:
- ``map_files(file_names)``: recibe una lista con los nombres de los archivos en la entrega del estudiante y debe devolver un diccionario que mapee cada ``test_name`` a un archivo. Si hay sólo un archivo, se puede devolver un diccionario con el mismo archivo para todos los tests.
- ``map_functions(function_names)``: recibe una lista con los nombres de las funciones en la entrega del estudiante y debe devolver un diccionario que mapee cada ``test_name`` a una función.

Se puede hacer de formas más complejas si se necesita.

### Evaluar entregas
Finalmente, para evaluar las entregas, se utiliza ``Evaluator.py``:
```python
from evaluator import Evaluator
evaluator = Evaluator(
    processed_submissions_folder='ruta/a/la/carpeta/processed',
    test_cases=TEST_CASES,
    map_functions=map_functions,
    map_files=map_files,
)
evaluator.evaluate_students()
```
Aquí, ``processed_submissions_folder`` es la ruta a la carpeta ``processed`` creada por ``UCursosDecompressor``.

Luego, se puede llamar a ``evaluator.evaluate_students()``, que evalúa todas las entregas en la carpeta ``processed``. Opcionalmente, se puede pasar:
- ``start_name``: nombre del primer estudiante a evaluar, si se quiere partir desde un estudiante específico.
- ``start_index``: índice del primer estudiante a evaluar, si se quiere partir desde un índice específico.
- ``end_name``: nombre del último estudiante a evaluar, si se quiere partir hasta un estudiante específico.
- ``end_index``: índice del último estudiante a evaluar, si se quiere partir hasta un índice específico.


Una vez se inicia la evaluación, se muestra en consola:
```
########################################
Evaluating Apellido1_Apellido2__Nombre1_Nombre2 
(coindide con el nombre de la carpeta del estudiante en processed)
########################################

========================================
Testing test_case_1
========================================
----------------------------------------
Inputs: [inputA1, inputA2, ...]
Outputs: [outputA1, outputA2, ...]
Expected: [expectedA1, expectedA2, ...]
Test passed
----------------------------------------
Inputs: [inputB1, inputB2, ...]
Outputs: [outputB1, outputB2, ...]
Expected: [expectedB1, expectedB2, ...]
Test passed
----------------------------------------
Inputs: [inputC1, inputC2, ...]
Test passed: Raised expected exception AssertionError
========================================
✅ All tests passed for divisores
========================================


========================================
Testing test_case_2
========================================
----------------------------------------
Inputs: [inputD1, inputD2, ...]
❌ Error running test for inputs [inputD1, inputD2, ...]
----------------------------------------
Inputs: [inputE1, inputE2, ...]
Outputs: [outputE1, outputE2, ...]
Expected: [expectedE1, expectedE2, ...]
----------------------------------------
...

========================================
========================================




Continue to next student? Press Enter to continue or anything to repeat.
========================================
```
En caso de simplemente presionar Enter, se continúa con el siguiente estudiante, si se ingresa cualquier otra cosa, se repite la evaluación del mismo estudiante. Esto sirve en caso de querer verificar si haciendo una modificación al código del estudiante, se logran pasar más casos de prueba, pues se vuelven a importar las funciones y programas.

El campo ``Outputs`` muestra el ``stdout`` si el test_case es de tipo ``INTERACTIVE_PROGRAM`` (es decir, muestra los prints del script), y si es de tipo ``FUNCTION``, muestra el retorno de la función.
