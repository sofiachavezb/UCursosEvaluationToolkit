# Configuration
TEST_CASES = {
    'minutos': {
        'type': 'function',
        'test_cases': [
        {
            'inputs': 1030, 
            'expected': 10*60 + 30
            },
        {
            'inputs': 1234, 
            'expected': 12*60 + 34
            },
        {
            'inputs': 0, 
            'expected': 0
            },
        {
            'inputs': 2359,
            'expected': 23*60 + 59
        }
        ]
    },
    'HHMM': {
        'type': 'function',
        'test_cases': [
        {
            'inputs': 10*60 + 30,
            'expected': 1030
            },
        {
            'inputs': 12*60 + 34,
            'expected': 1234
            },
        {
            'inputs': 0,
            'expected': 0
            },
        {
            'inputs': 23*60 + 59,
            'expected': 2359
        }
        ]
    },
    'program':{
        'type': 'INTERACTIVE_PROGRAM',
        'test_cases': [
            {
                'inputs': [830, 1115],
                'expected': ["2 horas 45 minutos"]
            },
            {
                'inputs': [800, 705],
                'expected': ["0 horas 55 minutos"]
            },
            {
                'inputs': [900, 900],
                'expected': ["0 horas 0 minutos"]
            }

        ]
    }

}

def map_functions(function_names):
    """Maps the normalized function names to their corresponding test cases."""
    hhmm = None
    minutos = None

    for name in function_names:
        if 'hm' in name:
            hhmm = name
        elif 'min' in name:
            minutos = name
    if not hhmm or not minutos:
        for i, name in enumerate(function_names):
            print(f"{i+1}. {name}")
        print("Enter the number corresponding to the HHMM function, empty for skip:")
        hhmm_index = input("HHMM index: ").strip()
        if hhmm_index:
            hhmm = function_names[int(hhmm_index) - 1]
        print("Enter the number corresponding to the minutos function, empty for skip:")
        minutos_index = input("minutos index: ").strip()
        if minutos_index:
            minutos = function_names[int(minutos_index) - 1]

    return {
        'HHMM': hhmm,
        'minutos': minutos
    }

def map_files(file_names):
    """Maps the normalized file names to their corresponding test cases."""
    funciones = None
    programa = None
    if len(file_names) == 2:
        f1, f2 = file_names
        if 'diferencia' in f1:
            programa = f1
            funciones = f2
        elif 'diferencia' in f2:
            programa = f2
            funciones = f1
    if not funciones or not programa:
        for i, name in enumerate(file_names):
            print(f"{i+1}. {name}")
        print("Enter the number corresponding to the funciones file, empty for skip:")
        funciones_index = input("Funciones index: ").strip()
        if funciones_index:
            funciones = file_names[int(funciones_index) - 1]
        print("Enter the number corresponding to the programa file, empty for skip:")
        programa_index = input("Programa index: ").strip()
        if programa_index:
            programa = file_names[int(programa_index) - 1]

    return {
        'minutos': funciones,
        'HHMM': funciones,
        'program': programa
    }