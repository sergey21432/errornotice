FROM python:3.11.4-slim-buster

RUN mkdir -p /usr/src/app
WORKDIR /usr/src/app

RUN pip install --upgrade pip
COPY requirements.txt ./
RUN pip install -r requirements.txt

COPY . /usr/src/app

# WORKDIR /usr/src/app/orcDB/instantclient_21_12
# RUN rm libclntsh.so libocci.so libocci_gcc53.so libclntshcore.so
# RUN ln -s libclntsh.so.21.1 libclntsh.so
# RUN ln -s libocci.so.21.1 libocci.so
# RUN ln -s libocci_gcc53.so.21.1 libocci_gcc53.so
# RUN ln -s libclntshcore.so.21.1 libclntshcore.so
# WORKDIR /usr/src/app

WORKDIR /usr/src/app/orcDB
RUN        apt-get update && apt-get install -y libaio1 wget unzip \
    && wget https://download.oracle.com/otn_software/linux/instantclient/instantclient-basiclite-linuxx64.zip \
    && unzip instantclient-basiclite-linuxx64.zip \
    && rm -f instantclient-basiclite-linuxx64.zip \
    && cd /opt/oracle/instantclient* \
    && rm -f *jdbc* *occi* *mysql* *README *jar uidrvci genezi adrci \
    && echo /opt/oracle/instantclient* > /etc/ld.so.conf.d/oracle-instantclient.conf \
    && ldconfig
WORKDIR /usr/src/app

CMD python botErrNotice.py