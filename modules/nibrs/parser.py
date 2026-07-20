import yaml
import pandas as pd
from io import StringIO
from pathlib import Path
from zipfile_deflate64 import ZipFile

class NIBRSParser:
    schema_file = Path(__file__).parent.joinpath("schema.yml")
    
    with open(schema_file, "r") as file:
        SCHEMA = yaml.safe_load(file)
    
    def __init__(self, nibrs_master_file: str):
        '''
        nibrs_master_file: Path to NIBRS master file (.txt).
        '''
        self.nibrs_master_file = nibrs_master_file

    def _get_code_for_segment(self, segment_name: str) -> str:
        try:
            return NIBRSParser.SCHEMA["segment_level_codes"][segment_name]
        except KeyError:
            raise KeyError("{segment_name} not supported at this time.")
        
    def get_column_positions(self, segment_name: str) -> tuple:
        return tuple(tuple(i) for i in NIBRSParser.SCHEMA[segment_name].values())
    
    def get_column_names(self, segment_name: str) -> list[str]:
        return list(NIBRSParser.SCHEMA[segment_name].keys())
    
    def parse_nibrs(self, segment_name: str) -> pd.DataFrame:
        segment_code = self._get_code_for_segment(segment_name)
        col_specs = self.get_column_positions(segment_name)
        col_names = self.get_column_names(segment_name)
        
        with open(self.nibrs_master_file, "r") as file:
            filtered_lines = (line for line in file if line.startswith(segment_code))
            
            segment_as_text = StringIO()
            for line in filtered_lines:
                segment_as_text.write(line)
            
            segment_as_text.seek(0) # reset the pointer to the very beginning
            
            out_table = pd.read_fwf(segment_as_text, colspecs = col_specs, names = col_names)

        return out_table

class NIBRSUnzip:
    def __init__(self, zip_file: Path):
        '''
        zip_file: Path to NIBRS master file (.zip).
        '''
        try:
            self.zip_file = zip_file
        except FileNotFoundError:
            raise FileNotFoundError(f"No {zip_file} found.")
        
    def _parse_zip_file(self) -> str:
        '''
        Returns the file name of the underlying ASCII file in zip_file. No other file should be present in zip_file.
        '''
        with ZipFile(self.zip_file, "r") as z:
            contents = z.namelist()
            
            if len(contents) > 1:
                raise ValueError(
                    (f"Expected one file in {self.zip_file}, "
                     f"but found {len(contents)} instead.")
                    )
            else:
                return contents[0]
    
    def _standardize(self) -> None:
        '''
        Once the ASCII file has been unzipped, it is renamed to the .zip file. If the .zip file is called "nibrs-2022.zip," 
        the ASCII file would be renamed to "nibrs-2022.txt." The motivation behind this is to standardize the naming conventions. 
        For some reason, the FBI does not follow the same file name scheme across years. The 2022 and 2023 .zip files unzip to 
        "2022_NIBRS_NATIONAL_MASTER_FILE_ENC.txt" and "2023_NIBRS_NATIONAL_MASTER_FILE.txt" respectively.
        '''
        try:
            ascii_file = ((self.zip_file).parent).joinpath(self._parse_zip_file())
            new_name = (self.zip_file).with_suffix(".txt")
            
            if new_name.exists():
                new_name.unlink() # remove existing file (if one exists) to avoid FileExistsError
            
            ascii_file.rename(new_name)
            print(f"{ascii_file} has been renamed to {new_name}")
        except FileNotFoundError:
            raise FileNotFoundError(f"No {ascii_file} found.")

    def unzip(self, standardize: bool = True) -> None:
        with ZipFile(self.zip_file, "r") as z:
            z.extractall(path = (self.zip_file).parent)
            print(f"{self.zip_file} has been unzipped.")    
        
        if standardize:
            self._standardize()
