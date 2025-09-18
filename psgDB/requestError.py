# import pandas as pd
# import os
from config import *
from psgDB.scripts import *
from psgDB.func import *
from datetime import datetime as dt
from datetime import timedelta as td

daysMin = 20160

# dir_path = os.path.dirname(os.path.realpath(__file__))

procMask = 'p4e_postprocmanager_ru_X_XX'

messageExcept = [
    'Шаблон отклонен, так как данные в нем не удовлетворяют всем условиям проверки. Пожалуйста, выполните проверку шаблона и исправьте ошибки.',
    'Шаблон не заполнен! Нажмите кнопку "Выбрать субъект РФ" на листе Инструкция',
    'Шаблон не заполнен! Нажмите кнопку "Продолжить заполнение" на листе "Титульный" для того, чтобы перейти к дальнейшему заполнению!',
    'Шаблон отклонен, так как Вы не указали регион.',
    'Шаблон отклонен, так как необходимо указать хотя бы одну территорию на листе Территории!',
    'Отчёт отклонён, так как не выбран регион!',
    'Шаблон отклонен, так как данные в нем не удовлетворяют всем условиям проверки. Пожалуйста, выполните проверку шаблона и исправьте ошибки. Если проверка шаблона не обнаруживаетошибок, проверьте, пожалуйста, не содержат ли ячейки шаблона ссылки на другие книги excel.',
    'Шаблон отклонен, так как c 01.09.2023г., согласно стандартам раскрытия, утвержденным Постановлением Правительства РФ №108 от 26.01.2023г., показатели раскрываемой информации необходимо направлять в новых шаблонах раскрытия информации ЖКХ.'
]

statusInMsg = ['ERRS', 'ERRUSER', 'STOP']

arrRequest = {}

dataPivot = {}


def reqErrProc(sphere, minTS=20160, idTB=0):
    arrRequest[idTB] = []
    compareTS = (dt.now() - td(minutes=minTS)
                 ).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3] + ' +0300'
    requestSQL = ('SELECT fq."TemplateCode", fq."FileGuid", fq."Status", fq."ResultLog" '
                  f'FROM {procMask}."FilesQueue" fq where (fq."Status" IN ' + joinSqlLst(statusInMsg) +
                  ' or fq."Status" = \'PROC\' and (now() -\'12 hour\'::interval) > fq."AuditDate") and ' +
                  f' fq."CreateDate" >= TIMESTAMP \'{compareTS}\' and ' +
                  f'fq."ResultLog" not in {joinSqlLst(messageExcept)}')

    arrTpl = dictTpl.get(sphere, None)
    if arrTpl:
        requestSQL += f' and UPPER (fq."TemplateCode") LIKE ANY(ARRAY{joinSqlLst(arrTpl, "[", "]")})'

    doRegion(procMask, requestSQL, dictReg=dictReg, cbFunc=doMsg, idTB=idTB)
    return arrRequest[idTB]


def reqPivotProc(sphere, minTS=20160, idTB=0):
    dataPivot[idTB] = []
    compareTS = (dt.now() - td(minutes=minTS)
                 ).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3] + ' +0300'
    requestSQL = ('SELECT fq."TemplateCode", fq."FileGuid", fq."Status", fq."ResultLog" '
                  f'FROM {procMask}."FilesQueue" fq where (fq."Status" IN ' + joinSqlLst(statusInMsg) +
                  ' or fq."Status" = \'PROC\' and (now() -\'12 hour\'::interval) > fq."AuditDate") and ' +
                  f' fq."CreateDate" >= TIMESTAMP \'{compareTS}\' and ' +
                  f'fq."ResultLog" not in {joinSqlLst(messageExcept)}')

    arrTpl = dictTpl.get(sphere, None)
    if arrTpl:
        requestSQL += f' and UPPER (fq."TemplateCode") LIKE ANY(ARRAY{joinSqlLst(arrTpl, "[", "]")})'

    doRegion(procMask, requestSQL, dictReg=dictReg, cbFunc=doPivot, idTB=idTB)
    return dataPivot[idTB]


def doMsg(records, regCode, idTB=0):
    for row in records:
        strVal = str(row[3])
        if strVal.startswith('Шаблон отклонен') or strVal.startswith('Шаблон не заполнен') or strVal.startswith('Отчёт отклонён'):
            continue
        if row[2] == 'PROC':
            reqMsg = f'Найдена новая ошибка - {dictReg[regCode]} ({regCode}).\n\n' + \
                f'Шаблон: {row[0]}.\n\n' + \
                f'GUID ответа: {row[1]}.\n\n' + \
                f'Превышено время обработки (12 часов).\n\n\n'
        else:
            reqMsg = f'Найдена новая ошибка - {dictReg[regCode]} ({regCode}).\n\n' + \
                f'Шаблон: {row[0]}.\n\n' + \
                f'GUID ответа: {row[1]}.\n\n' + \
                f'{row[3]}.\n\n\n'
        arrRequest[idTB].append(reqMsg)


def doPivot(records, regCode, idTB=0):
    dataPivot[idTB].append({dictReg[regCode]: len(records)})

# ToDo: закомментировать
    # df = pd.DataFrame(records)
    # if (not df.empty):
    #     with pd.ExcelWriter(dictReg[regCode] + '.xlsx') as writer:
    #         df.to_excel(writer)
