def isSchemaExists(nameSchema):
    """проверка существования схемы"""
    return f'SELECT EXISTS(SELECT 1 FROM pg_namespace WHERE nspname = \'{nameSchema}\');'


def joinSqlLst(lst, start='(', end=')'):
    """преобразование списка в строку"""
    return f'{start}\'' + '\', \''.join(lst) + f'\'{end}'


def getTS(minutes=0):
    """получение времени"""
    return f'select now() - interval \'{minutes} minutes\''
