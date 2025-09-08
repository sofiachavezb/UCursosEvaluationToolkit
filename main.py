from UCursosDecompressor import UCursosDecompressor
from Lab3.lab3_scripts import TEST_CASES, map_functions, map_files
from evaluator import Evaluator

zip_file = "laboratorio3_ pregunta 1"

decompressor = UCursosDecompressor(
    zip_file=zip_file,
    section_folder=None,
    lab_folder='Lab3',
    question_folder='P1',
)

decompressor.extract_in_folders()

evaluator = Evaluator(decompressor.processed_folder, TEST_CASES, map_functions, map_files)
evaluator.evaluate_students()