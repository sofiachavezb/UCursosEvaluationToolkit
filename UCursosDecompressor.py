import json
import os
import shutil
import zipfile
import unicodedata

class UCursosDecompressor:
    """
    A class to decompress and organize student submission files

    Note that U-cursos zip file contains
    - A single file if the student submitted only one file, such as "student_name.py"
    - A zip for each student that submitted more than one file, such as "student_name.zip"

    This class handles the extraction and organization of these files into a structured format.
    It first extracts the contents of the provided zip file into a designated 'raw' folder,
    and then processes each student's submission accordingly in the 'processed' folder.

    Is not necessary to have already created any folder, all required folders will be 
    created with the following structure
    ./section/lab/question is an optional parent folder if you want to process several questions or section
    Then it creates
    ./raw/student_name/
    ./processed/student_name/
    Regardless of the number of files submitted.
    """
    def __init__(
            self, 
            zip_file:str,
            section_folder:str=None,
            lab_folder:str=None,
            question_folder:str=None,
            raw_folder="raw", 
            processed_folder="processed", 
            ):
        """
        Initializes the UCursosDecompressor.

        Args:
            zip_file (str): The path to the zip file with all the students submissions.
            section_folder (str, optional): The section of the course, e.g. "S3"
            lab_folder (str, optional): The lab folder name, e.g "Lab1"
            question_folder (str, optional): The question folder name, e.g "P1"
            raw_folder (str): The folder where the zip file will be extracted.
            processed_folder (str): The folder where each student decompressed file will be decompressed.
        """
        if not zip_file.endswith(".zip"):
            zip_file += ".zip"
        
        zip_path = None
        zip_paths_tried = []
        parent_folder = os.getcwd()
        candidate_zip_path = os.path.join(parent_folder, zip_file)

        if os.path.exists(candidate_zip_path):
            zip_path = candidate_zip_path
            print(f"Found zip file at: {zip_path}")
        zip_paths_tried.append(candidate_zip_path)

        if section_folder:
            parent_folder = os.path.join(parent_folder, section_folder)
            candidate_zip_path = os.path.join(parent_folder, zip_file)
            if zip_path is None and os.path.exists(candidate_zip_path):
                zip_path = candidate_zip_path
                print(f"Found zip file at: {zip_path}")
            zip_paths_tried.append(candidate_zip_path)

        if lab_folder:
            parent_folder = os.path.join(parent_folder, lab_folder)
            candidate_zip_path = os.path.join(parent_folder, zip_file)
            if zip_path is None and os.path.exists(candidate_zip_path):
                zip_path = candidate_zip_path
                print(f"Found zip file at: {zip_path}")
            zip_paths_tried.append(candidate_zip_path)

        if question_folder:
            parent_folder = os.path.join(parent_folder, question_folder)
            candidate_zip_path = os.path.join(parent_folder, zip_file)
            if zip_path is None and os.path.exists(candidate_zip_path):
                zip_path = candidate_zip_path
                print(f"Found zip file at: {zip_path}")
            zip_paths_tried.append(candidate_zip_path)

        tried_paths_str = "\n".join(zip_paths_tried)
        assert os.path.exists(zip_path), (
            f"The provided zip file does not exist in any of the following paths:\n{tried_paths_str}"
        )
        self.raw_folder = os.path.join(parent_folder, raw_folder)
        self.processed_folder = os.path.join(parent_folder, processed_folder)
        
        os.makedirs(self.processed_folder, exist_ok=True)
        os.makedirs(self.raw_folder, exist_ok=True)
        self._process_zip_file(zip_path, self.raw_folder)

        self.allowed_extensions = (".zip", ".py")

    def _normalize_name(self, full_name):
        """Normalizes a full name for consistent matching."""
        normalized = unicodedata.normalize('NFKD', full_name).encode('ascii', 'ignore').decode('utf-8')
        normalized = normalized.lower().replace(",", "").replace(" ", "_")
        return '_'.join(filter(None, normalized.split('_')))
    
    def _process_zip_file(self, zip_path, dest_folder):
        """Decompresses a zip file to the destination folder."""
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(dest_folder)
            print(f"Decompressed '{os.path.basename(zip_path)}' to '{dest_folder}'")
            return True

        except Exception as e:
            print(f"Error decompressing '{os.path.basename(zip_path)}': {e}")
            return False

    def _copy_file(self, source_path, dest_folder):
        """Copies a file to the destination folder."""
        try:
            dest_path = os.path.join(dest_folder, os.path.basename(source_path))
            if not os.path.exists(dest_path):
                shutil.copy(source_path, dest_folder)
                print(f"Copied '{os.path.basename(source_path)}' to '{dest_folder}'")
                return True
            else:
                print(f"'{os.path.basename(source_path)}' already exists in '{dest_folder}'. Skipping copy.")
                return False
        except shutil.SameFileError:
            print(f"'{os.path.basename(source_path)}' already exists in '{dest_folder}'. Skipping copy.")
            return False
        except Exception as e:
            print(f"Error copying '{os.path.basename(source_path)}': {e}")
            return False

    def extract_in_folders(self):
        """Decompresses and organizes student submission files into individual folders."""
        print("\nStarting file processing individually...")
        for filename in os.listdir(self.raw_folder):
            source_file_path = os.path.join(self.raw_folder, filename)

            name_parts = filename.split('_')[:-1]
            if name_parts:
                student_folder_name = f"{'_'.join(name_parts)}".strip()
                dest_folder = os.path.join(self.processed_folder, student_folder_name)
                os.makedirs(dest_folder, exist_ok=True)

                if filename.endswith(".zip"):
                    self._process_zip_file(source_file_path, dest_folder)
                elif filename.endswith(".py"):
                    self._copy_file(source_file_path, dest_folder)
                else:
                    print(f"Unexpected file type for '{filename}'")
                    copy = input(f"Do you want to copy '{filename}'? No for skip, anything else ('y', '', etc) for copy ) ")
                    if copy.strip().lower() not in ['n', 'no']:
                        self._copy_file(source_file_path, dest_folder)
            else:
                print(f"Could not determine individual folder for '{filename}'. Skipping.")
                
        print("\nProcessing complete.")

if __name__ == "__main__":
    # Get section number from argv
    import sys
    _, zip_filename = sys.argv
    decompressor = UCursosDecompressor(zip_filename)
    decompressor.extract_in_folders()
    print("Decompression and organization complete.")