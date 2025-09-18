import telebot as TB
from psgDB.requestError import reqErrProc, reqPivotProc
import time
from datetime import datetime as dt
from config import *
import calendar


API_TOKEN = ''
link = ''

bot = TB.TeleBot(API_TOKEN)
btn = TB.types

arrAuth = []


def answerErrDB(Msgs, id):
    for idx, request in enumerate(Msgs):
        bot.send_message(id, request)
        if idx % 15 == 14:
            time.sleep(60)
        else:
            time.sleep(3)


def reqDB(sphere, id):
    arrMsgs = reqErrProc(sphere, idTB=id)
    if arrMsgs:
        bot.send_message(id, 'Неисправленные ошибки за последние две недели:')
        answerErrDB(arrMsgs, id)
    while True:
        nowTS = dt.now()
        hWork = nowTS.hour
        if 8 < hWork < 20:
            circleMsg = 'Новые ошибки за последние 10 минут:'
            minCheck = 10
            secSleep = minCheck * 60
        else:
            circleMsg = 'За последние сутки не исправлены следующие ошибки:'
            upTS = dt(nowTS.year, nowTS.month, nowTS.day + 1, 8, 0, 0, 0)
            secSleep = (upTS - nowTS).total_seconds()
            minCheck = 24 * 60

        time.sleep(secSleep)
        nowTS = dt.now()
        arrMsgs = reqErrProc(sphere, minCheck, idTB=id)
        if arrMsgs:
            bot.send_message(id, circleMsg)
            answerErrDB(arrMsgs, id)


def answerPivotDB(Msgs, id):
    sumErrs = sum(sum(dict_.values()) for dict_ in Msgs)
    res = 'Общее количество ошибок: ' + str(sumErrs) + '.\n'
    for dictMsg in Msgs:
        for key, value in dictMsg.items():
            if (value):
                res += str(key) + ': ' + str(value) + '.\n'
    bot.send_message(id, res)


def reqPivot(sphere, id):
    arrMsgs = reqPivotProc(sphere, idTB=id)
    answerPivotDB(arrMsgs, id)


@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id, 'Введите пароль для доступа к чат-боту.')


@bot.message_handler(func=lambda message: message.text == 'p4')
def getSphere(message):
    chatID = message.chat.id
    bot.delete_message(chatID, message.id)

    if chatID not in arrAuth:
        arrAuth.append(chatID)
        bot.send_message(chatID, 'Пароль верный. Доступ разрешен.')

    kb = btn.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btns = []
    for sph in sphere:
        btns.append(btn.KeyboardButton(sph))
    kb.add(*btns)
    bot.send_message(message.chat.id, """\
        Привет. Я буду присылать информацию о новых ошибках при обработке шаблонов на НТП (только БД Postgre) либо собрать количество ошибок обработки по регионам.
    Ты можешь выбрать команду, чтобы сузить круг получаемых сообщений об ошибках только своей сферой. Выбрать можно только один раз. Чтобы изменить выбор, надо перезапустить чат со мной (удалить чат и начать заново).
    Выбирай и жми кнопку.\
        """, reply_markup=kb)


@bot.message_handler(func=lambda message: message.text in sphere and message.chat.id in arrAuth)
def doNotice(message):
    msg = message.text
    chatID = message.chat.id

    kb = btn.ReplyKeyboardMarkup(resize_keyboard=True, row_width=1)
    kb.add(btn.KeyboardButton('Свод по регионам'))
    bot.send_message(chatID, 'Ищу ошибки обработки шаблонов.', reply_markup=kb)

    reqDB(msg, chatID)


@bot.message_handler(func=lambda message: message.text == 'Свод по регионам' and message.chat.id in arrAuth)
def doPivot(message):
    reqPivot(message.text, message.chat.id)


# bot.polling(none_stop=True, interval=5)
bot.polling(none_stop=True)
