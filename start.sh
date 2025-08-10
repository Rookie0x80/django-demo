#!/bin/bash

cd $(dirname $0)

# 使用Python运行Django服务器
py manage.py runserver 0.0.0.0:8000
