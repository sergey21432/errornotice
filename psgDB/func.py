import psycopg2 as psc
from .configDB import *
from contextlib import closing
from .scripts import *

def getConn(ip=hostProd, login=logDef):
    """функция для получения коннекта к БД"""
    if not login:
        login = logDef
    passw = dictPass.get(login, passDef)
    return psc.connect(dbname='postgres', user=login,
                       password=passw, host=ip)

def getRegHost(regCode):
    """получение хоста по коду региона"""
    return dictHost.get(regCode, hostProd)


def log(message, fileName='log.txt'):
    """логирование действий"""
    with open(fileName, "a",) as text_file:
        if isinstance(message, str):
            text_file.write(message + '\n')
        else:
            for msg in message:
                text_file.write(msg + '\n')


# changeDB:
    # True - изменение данных БД
    # False - получения данных из БД
def doRegion(schemaMask, reqSQL, dictReg, changeDB=False, loginMask=None, cbFunc=None, idTB=0):
    """тиражирование запроса по регионам"""
    for regCode in dict.keys(dictReg):
        schema = schemaMask.replace('X_XX', regCode)
        req = reqSQL.replace(schemaMask, schema)
        req = req.replace('X_XX', regCode)

        if loginMask:
            login = loginMask.replace('X_XX', regCode)
        else:
            login = logDef

        # подключение и проверка
        try:
            with closing(getConn(getRegHost(regCode), login)) as conn:
                # проверка наличия схемы
                with conn.cursor() as cursor:
                    try:
                        cursor.execute(isSchemaExists(schema))
                        blnExists = cursor.fetchall()
                        if not blnExists[0][0]:
                            print('Schema not found ' + schema + ' for ' +
                                  dictReg[regCode] + f'({regCode}).')
                            continue
                    except:
                        print('Error: schema' + schema + ' for ' +
                              dictReg[regCode] + f'({regCode}).')
                        continue

                # исполнение запроса
                try:
                    doReq(conn, req, changeDB, cbFunc, regCode, idTB)
                    print('Execution request for ' +
                            dictReg[regCode] + f'({regCode}).')

                except:
                    print('Error: execution request for ' +
                            dictReg[regCode] + f'({regCode}).')
        except:
            print('Connection error: ' +
                  dictReg[regCode] + f'({regCode}).')


def doReq(conn, req, changeDB=False, cbFunc=None, regCode='', idTB=0):
    """исполнение запроса"""
    with conn.cursor() as cursor:
        log(req)
        cursor.execute(req)
        if changeDB:
            if cbFunc:
                records = cursor.fetchall()
                cbFunc(records, regCode, idTB, conn)
            else:
                conn.commit()
        else:
            records = cursor.fetchall()
            if cbFunc:
                cbFunc(records, regCode, idTB)
            else:
                return records
