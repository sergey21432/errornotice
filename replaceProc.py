import psycopg2 as psc
import os
from psgDB.func import *
from contextlib import closing
from config import *

hours = 300
dir_path = os.path.dirname(os.path.realpath(__file__))

arrProc = ['common_validate_fields_existence', 'common_update_statement',
           'common_redefine_field_types', 'common_get_dictionary_value']

arrReplace = [
    ('postproc_ru_9_99', 'p4e_postprocmanager_ru_X_XX'),
    ('tpl_data_ee_ru_9_99'),
    ('eas_ru_9_99', 'eas_data_ru_X_XX'),
    ('p4e_connectionrates_ru_9_99_contextdata')]


def requestProc(procName):
    schemaCheck = arrReplace[0][1]
    requestSQL = (f'SELECT pg_get_functiondef((select oid FROM pg_proc where proname = \'{procName}\' and '
                  + f'position(\'{arrReplace[0][0]}\' in prosrc) > 0));')

    # requestSQL = (f'SELECT pg_get_functiondef((select oid FROM pg_proc where proname = \'{procName}\'));')
    # procCode = (f'INSERT INTO {arrReplace[2][1]}.tm_logical_indexes ("Guid" , "Code", "Name", "IndexFormId", "AuditDate") ' +
    #     'values (gen_random_uuid(), \'R2_L.DATACONC\', \'Конкатенация всех показателей листа\', ' +
    #     f'(select t."Id" from {arrReplace[2][1]}.tm_index_forms t where t."Code" = \'CONNECT.EE.1135.TECH.C1.EIAS\'), now());\n' +
    #     f'INSERT INTO {arrReplace[2][1]}.tm_physical_indexes ("Guid", "Code", "Name", "LogicalIndexId", "UnitId", "AuditDate") ' +
    #     'values (gen_random_uuid(), \'R2_L.DATACONC.ЧСЛ\', \'Конкатенация всех показателей листа, Строка\', ' +
    #     f'(select l."Id" from {arrReplace[2][1]}.tm_logical_indexes l  where l."Code" = \'R2_L.DATACONC\' and l."IndexFormId" = ' +
    #     f'(select t."Id" from {arrReplace[2][1]}.tm_index_forms t where t."Code" = \'CONNECT.EE.1135.TECH.C1.EIAS\')), 2, now());\n' +
    #     f'ALTER TABLE {arrReplace[1]}.connect_ee_tech_s1_pril1 add COLUMN L_DATACONC varchar(990) NULL;\n' +
    #     f'COMMENT ON COLUMN {arrReplace[1]}.connect_ee_tech_s1_pril1.L_DATACONC IS \'Конкатенация всех показателей листа\';')

    with closing(getConn(hostDev, 'postgres')) as conn:
        records = doReq(conn, requestSQL)
    procCode = records[0][0]
    for valTuple in arrReplace:
        if isinstance(valTuple, str):
            procCode = procCode.replace(
                valTuple, valTuple.replace('9_99', 'X_XX'))
        else:
            procCode = procCode.replace(valTuple[0], valTuple[1])

    # with open("procCode.txt", "w", encoding='utf-8') as text_file:
    #         text_file.write(procCode)

    doRegion(schemaCheck, procCode, dictReg, True)

    reqWrite = f'ALTER PROCEDURE {arrReplace[0][1]}.{procName} OWNER TO sobr_tpldeveloper;\nGRANT ALL ON PROCEDURE {arrReplace[0][1]}.{procName} TO sobr_tpldeveloper;'
    doRegion(schemaCheck, reqWrite, dictReg, True)


# for procName in arrProc:
    # requestProc(procName)
