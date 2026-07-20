'''
Test suite for NIBRS parser.
'''
from modules import NIBRSParser
from modules import raw_tables

def test_schema():
    '''
    Integration test for alignment between schema used in NIBRS parser and schema defined in SQLAlchemy model.
    '''
    nibrs = NIBRSParser.SCHEMA
    
    assert "segment_level_codes" in nibrs \
        , f"{NIBRSParser.schema_file} must have a `segment_level_codes` key."
    
    sqlalchemy_model = raw_tables.Base.metadata.tables.values()
    table_names = set(nibrs["segment_level_codes"].keys())
    assert set(nibrs.keys()) - {"segment_level_codes"} == set(table_names) \
        , f"All keys under `segment_level_codes` in {NIBRSParser.schema_file} must also be top-level keys."
    assert set([table.name for table in sqlalchemy_model]) == set(table_names) \
        , f"Table names in SQLAlchemy model must match the keys under `segment_level_codes` in {NIBRSParser.schema_file}."
    
    for table in sqlalchemy_model:
        sqlalchemy_schema = set(column.name for column in table.columns if column.name != "db_id")
        parser_schema = set(nibrs[table.name].keys())
        assert sqlalchemy_schema == parser_schema \
            , f"{table.name}'s schema in SQLAlchemy model does not match {NIBRSParser.schema_file}."
