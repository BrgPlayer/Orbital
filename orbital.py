#!/usr/bin/env python3
"""
ORBITAL - a gravity slingshot puzzle game.

Aim a probe, launch it, and let the planets' gravity bend its path into
the docking ring of the target station. Launch counts as burn #1; you
have a few correction burns per mission. Docking in as few burns as
possible earns stars, and data cores are hidden extras along the way.

Pure Python standard library (tkinter). No installs needed:
    python orbital.py

Controls
--------
  Mouse drag (before launch) : aim - or use the Angle / Power sliders.
                               Releasing the mouse only aims, it never
                               launches. A fresh mission starts with no
                               aim shown.
  SPACE                      : launch (the only trigger)
  Mouse drag (during flight) : aim a correction burn - time freezes
                               while a burn is aimed
  SPACE                      : fire the aimed burn
  Arrow keys                 : Left/Right angle, Up/Down power
  U                          : undo the last burn (or the launch)
  R                          : reset the mission
  Esc                        : pause / resume
  P / N                      : previous / next mission (when unlocked)

Extras
------
  Some planets move on orbits - the mission clock runs while you aim,
  so timing is part of the shot. Wormhole pairs teleport the probe,
  keeping its velocity. Skimming a planet closely scores a flyby.
  The Random button builds a fresh mission that is verified beatable
  before you see it, and the Editor lets you build your own missions
  and save them next to the campaign.

Tuning knobs live in the CONFIG section below; mission layouts in LEVELS.
"""

import base64
import copy
import json
import math
import os
import random
import shutil
import sys
import threading
import time
import zlib
import tkinter as tk
import tkinter.font as tkfont
from tkinter import filedialog, messagebox

# App icon (64x64 PNG, base64): blue planet, orbit ring, probe and
# gold station. Embedded so the window icon needs no external file.
ICON_PNG_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAdYklEQVR42s17eZhdVZXvb+29"
    "z3DHqro1pFIhYyVkghBCGARBzEOZFAQFnz6xpVG79aEN2jTaDqj4FPv5GrWfEyqKLQq24sBj"
    "9CFgMIAJYJAkCGQglaTm4c73nrP3Xv3HObfq1kCMQn+ft779nfvde+rcvea1fmttwtwvipcF"
    "gExmVbslbADzGgueB7AEwPjrehEAK0BDDDxLVj9RLu8Zir8T8dXO9U8zX6Jxo9+6+nRp7RUM"
    "/DcARxHRy6aaQOD/Qt4RAAaDmfuJxIMEurmc3/VAM23MTETEczDgEgn8h0mlls5j6X0RRO8g"
    "EJhtQ+D25UqemUFE/9WaQABR43eY+ac2CD5Uq+3ZP8mjOTRAAjCJ7NEnkpC3E2gpYC0zbKTy"
    "L3/XBPCSxQvG9714sI3n1r6X93wiME/SZgHm6GMpwHyoXC6+jcO+R/r7+9t7enqGmZlEk2qY"
    "RHblRiL5KwBLGVbX6qEwxioi8YpslgF6sa9/GvHG2OZNvyzi6/UA1jIQMUIAJAESzEaDqMfz"
    "Ev/vnAsuf9P8+fNVwy9Q400qta4DKtwK0CIi1mGo5TFrV5b6B4b80dEJRyn5ikip2QSsZbS2"
    "ZouVSiURhlr9OaYRC3uKkdZi2ZKFtcGhEadcrspUKpGv1+sZ5oYDZEMkZaDDgaD03AYAAwBI"
    "AJcQAMsq/BIJtciyMZ7n6UwmXcoXSkprTUJQZAE0aV7TdjL52REsEiK6ErGxFsesXXEglUpW"
    "G5I70hWEZnITQggEQYhUKmkcRzEAaG18bmyUCCAhmW3oOV53unXtdyKFvC7ioN92zKsUsIXZ"
    "mtgXIJHwCoVCKSulhJQCHLluiiRnkUola9lMunKofzCnlPqL1VhrAynFn+0YF/TMO9g/MNxt"
    "rZVaG/TM79TFUlkW8iVyPRfW2lnPjDwCW0FKWLJnV8Z23C8AQFq8L7YEJhCsZaSSqWDV0b3j"
    "1kaWYi2o4WCFkKhV697Q8FiblDJ6cPwdEXEUYghHshxHMZEAQNOec/gFJJKJauN3CIDreJxO"
    "pw0JEQtdNP8PWwaSCX9MKafMDCaD9wMAZbNrckbQDhB1A2wBCHDELSEFs7XEANpzbfsnJiZ6"
    "jGVFzYGk6T0RIdQaAEEpGT2EDu8VQdS4j4UQxhqrjiQ+hIGBciQEEYy1qJYrWLp04UihWM5U"
    "qjVPzPTbDJAgDQYxINlynqU4RmhFG4lEd+OWhj2TIDAzgQiCCKVyucsyJM20+ab7tTGYP78r"
    "39WVm5hSwbkXkWASBGssGIBSUudyrQOMhkwPv1zPYRH/ZnuuVa9YsSwYHB7N1YPQFUI0tHHq"
    "WURghuLIxFlI0SKYTxUSYk10I2y8tcYWIRBtMJtJ68ULF7AONYn4oXP8MTFBkuSVK3p3KSkD"
    "TD6v+Q8QIARBSEZbZLNpq6RkHVpnZHj8KBGrLkUEWBEvaiyQJRCDQQSCNYx0Omnbc606DHTD"
    "XUeaoS2MsRBNNMV7sAQBWFpDqbZjPy9IfoRZmyhuvrxYHIYaIMBRDd8wK3xBa4tlyxZOHDo0"
    "mFqwYL4dHBp2atW6EFIwM4jZwloLNgyOnBBICIg4ikSRBGBmBpjDUIt6rY5sNh1ayw6DYY1F"
    "a0s2tGypUCgpIWOTbAqJ1tpvqEhPpjuYl5HowHGjMMQc+aFZTCCABMH1POv5Pu969gWP2cJq"
    "DVhLkBKO4yKR9E26p/vRZEtryRqjquWiqJQrXjVfTAWVcgZh2KmUyvqJBAkSOPbYVTDGFPfs"
    "7WtzHEVBPcS8eR310BgaG88rT6npOTwRIEioPzeZjeoCiu2b50h0iGwsNWaGlGJSO4QQsNYi"
    "DEI89fjWHJSHru55dtGypWbhkiWmu6fHdnR1mnS2lf2EZ067+MzxlI+qjUNUCHClDIwMgv/w"
    "5BP02wceoCc3P9Q2sON3y887528WLe9dknv3314Nr6sLru9h57N70kSA53kvGaYplVt3gyB1"
    "7ZGYADPD81y21iIMNc2Ms0TEQRjSyhVL9teD0E0mEh179vZJBlOtUkVQqcJPp7Fi9Wp9wqtO"
    "DlauWa09PyHq9Yo98GKfHDh0UPb3HRJjI8OyWCzb5Pyeh4IwrDOTSKTTti2Xq89bvCQ4eu2a"
    "8ISTT3FWrvFdXYNz5107Dp21RJ5y+gmrjjvn3HfyfQ88KlrasmyNpca+Z1ASmQDzTZTJrb+B"
    "hPiTDCAiaG3Q1po1Wmsqlasi8rY8Q0MYnusEJAQRQY2OjBEz4+jVq8ym886trV23Tmtj8OyO"
    "HWr71m1qfHiovvv53dkwDKOKTEpIpaLkiKPfBQOWLbQ2YFgYa8ss5KDf2v7iBz5+bf/177/w"
    "1DJw1LXbjdxUf5E/9MY320JglVKSme0cds2GSEmGvUlNxz/oMNIHlFSYyBdlQ53nghSklAhC"
    "4xbzY3A8F6895+z6ORdeUE9ns3bblsfcr3z+C5nnduwSMCUAHuYv6A4ECSQSSShHQSrFzAy2"
    "lprKbxIAcp2ZiVKp1MoWKSHEMl0tL9v94H14YHGKl2/YSO2pVj7vuGWi9+7v//7kky7y29rb"
    "1miOcxvMDYXEGjCHCTDD2CkbPpIIIIRAqVgEEeHMs19ff8ObL6rV63W68z/u8Lc8+JBr6gW0"
    "zVsQLFyxopLr6al7qZQJgkCaeh35wQF3aH9fcnxkzLMMeIlEnGRNaVgi4ZVr1XpSSBlqbVwG"
    "o1atsTGWehf38KZXn0DnX3j22IUXvq58++92/+q/n3nBxtZ0cp2xZgYTpjSAMh3rb6CZPiDO"
    "An3fC8vlqvun0nQpJYIgQKVYwkmvPi18x3vfXalWqnTbLbckntr8iAMpseE1Z4wee/Z5ea9n"
    "OcrW8ct169bCUIGIXSls2lP1FNXr9f49vOvX92ef27atzVgrhePFjhewhiGVsKecvP63T/5+"
    "5/GeUrViudohBKFWC1CrVi20rax73aZ7f37vTfP+780P7/jyB973lnQ61W6taVLXmAFsb6JM"
    "x4YbiOQ0BjAzXNcxPT1dpb17D7QIKebGgSgiPj8+gVxHB7/vQ1eVOuZ12Vu/fXPyicd+59ha"
    "DatO3FA4813vHay0LU7sPjCWy48XksZYEDFEXNOyZVhmkBDItmRqq5Z2jYzs2q423/q9bjvS"
    "B/ISM+MpO46qZdKp8ZHRiR4hiImIhBAQQmB8fKK68Y1v+uX3f3xD+/mbrhgdeHLbW6XrWDCL"
    "ORkwVxRgZhhjMRcOwGAIIcHWojA2hvMvubh+6d+8s3rXT3/m3fHD2xMkCEoInHbh+f0r3/y3"
    "lSeeHVyQH8/7nivhuA6EENwEV8VMsDDGUFDXCEIN1/Ng6jWMP3YPSs9sgXD9WRHJzmmibJVy"
    "xNjExJ5btmz9jXSE846TNp7amskstdbGFW3EALCJnSBhrsIBjojLXJr+nZIKtVoNzIxrP3d9"
    "qffo5eZT//hPmb3PvSDbOju4WirTWZe9va9z01vx60d39nqORLYlyUJIElKCRIzXxcRby1H5"
    "agyElPC04jAIiaVA7oyLIBNp5Lf9KmYCT/ocJSgCRabtj4Sxxqb8xLLPX33ljn+/9xZatmHj"
    "08M7dywlJRlgaqZZRL5hRrERZ4bcDHjE/yEdhVKphNZcm/3K927KV6tVuvKyK1oOHTgkc11d"
    "KOeLdNobzhvo3PRWPPLYMwvTKZcT6QQc1yPX9+D6Hjzfg+u7cH0PjufC8Rw4rgPlOJCOA+Eo"
    "Uq4LqRRI19Fy4uuQPvY02KAGCDm5n6gcmL13ZpDjuvzC9qdX7n2+JD/yuc+M9fR0lkNtBJFo"
    "KtUF1GwGvHSiK6WD4kQey1Ys19d/+V+LP/jWdxJ3/vB2v6WrE0rKMAzD2uJVK2j1pVeUH3h0"
    "Z29LJsHKc8lx3SjEOQ5EDH400GZrLay2MEKDBIFCgonlrBrRSNfRetLZCIcPIhjqAzleXLnT"
    "YaKSIF2rtw4PDEBL5Ty350CtJZtJGWMI4DiJExBzKcAc+AOkUigWClixZrX+7Jf/d/HGz34+"
    "deePf+rnerrZMkNIWevItfSd/o7LR7btGjjKcyWUGxHveJG0J6Wf8OD40efKdSFdFUlfKUhH"
    "QSoJKSWEFJEWCAHpuMie+PpYAxow10tX20wA2LqlQr7almsXTKgiKruN63q60ZsQsxOh2dog"
    "pUSlXMGS3mXmM/96Q/H6j3wy8/gjW9zcvE5orUlKwYV8IZPpWXBU2H20yo8XPD/hsVQSylGR"
    "ensuXM+F6/vwYtVXrgPlqDgBklAqIlrImAFKQkiCVAowIfz5S+EvWgkO63FqdDi8gQAiVo4j"
    "wiAQRCQsMxKpZNjZkasayyAlWMz1GEHERhus6F28qz3XNlSt1tDS0mJv+LcbCzde/4X0ju1P"
    "q1x7DibUk5W2AHDc688d2b1/pMPzFEhKmpSoo+A4TqQBCR+u58FxnBnSljHhImZCFNJINF8J"
    "qeXrmzALQFIk7BmLiQGSTqF74SIxcOigIcspJSRKhZJ/4OBAxpESbC3N6QSZQUop7N13aHk+"
    "X2y31uLTN36h+ONbf5TY8tBmpy3XDq3NpNMx2lBrRy7wenqpkC/5jqsghGgiKsrvlaPgeJGq"
    "CykgY8ImFxEExT6icRUCJAhCCsBquF1HQaTbAGvBDFSqwZy2wMxwPJdaU4nsH//wjFZSpm2M"
    "KyglJx2hmLKnmSvCLMdGx+Tl73tvZWxkTPz4lh/6Hd3zQm0MN8HcrEONzoVHVcrwPGMMhBQs"
    "YolRVHeDRFTUTG+ExLDVpDOPn0kiAudE8/cRuCATaThtnTA6hJ/09amnrh9igKftXRCFWqO7"
    "s2PRwV1Pr7/n5u+c7ycSMvpdAjdB++IwXhTVag3LV600p555evDFT38uncpksKBn3i5HqVqU"
    "U0Qwk7UWrfPm1ct14wqKMb0GMXHuYKNEByYMYbSBNRaWG8zgOeqUGVEpfktSQWXaAGZYG+0/"
    "mUzoxn4AQAqJcrmC0848o7rnud1q+FB/h3KcOemcOw9AVNjUa3Vc/v73ln966+2J/ESePM/j"
    "PXsPrBNSBEsXL3jCWgBEDAYS2aypBU3dnUaSE2d51hgYrWF0fDURE9haWBvdO5nuNr+fa9Ne"
    "AkQCQahpy2NPd1UqNUc0eTNrGb7v48yzzwruv/Me30v43JD+DG8XhcGZ2i+EQKVSwfqNJ+jO"
    "rk7+1d33eS2trbDWkJSEMNSZg4cGj5EyljVNyYqjDgo3CGdrJ4nW2kCHIXTMCDuNCXaKYRzr"
    "RDMTmnvqRMzMaMmmRxb0dB3gCDdgIkApiWKhgNe94dz6yNAwbX/iSZVOp8hanm3l4iXCYCT9"
    "AK9/43m1B+97wK3X6mjmMDOENuxNZV8CtVJJ+o7UcW4v2Fq2seQj6Ufqr0MNE2pYo2FCE5mF"
    "NmATpcNsLTg2jcaK8/FG8QBbr5EQAsVipXNsLH9UXA8QkUAYarS0tvKb335p9Xtf/1bK931Y"
    "w/B9r0BEdmaYF7PdAEFrjY7ODl62fJnZ8vAjXjKVgrF2Vv3fAEKFkMgPDbsJT4bGAsS2ZFmQ"
    "NdZE0jcwYSz9UE9ejY6YYI2d1IZJJhgLywxYNjbyoFVmgK2BKU3EnZ/pDkIIgWKhiA9/8qOl"
    "LQ8/4r7wxxekn0iCwQiCMMU8u7CfFQWEEKjV6uhdtUIXCkUa6B8QrudidrRodHVAynUwcvCg"
    "79qATlk+78avXbbxXQQ7bsiVRms2WhsThhxJv8GE2A9oDWMaPmHSLNgyG7bGGuFKAsr/65Lj"
    "33vW+sWf1UGddX6ESTlNzVlAOQ5GR8Zw6TvfXst15uwt37w52ZbLwVgT1QeAjJsNTU0dMYcJ"
    "iEgDFixabAb7B0S9Hr5UtsWNgkk6iseGx3wz9KIZN3TShsXeyDcvO/6KFocfNyxJw5GhBcW+"
    "wJpQm8mljTGhia7G2Ejyggw50pAjWlz8/v+8df27z18//4Wn+/JnBMP9ZEp5hlRTUJ3jYHxs"
    "AqeeeXr4lv9xafW6D38s4zhOo25s9Dbn7D2K2X6RwBbo6MjZkcFB5bkqdJQKMKPdydxchxEs"
    "C9q9+UHX8Z1jj/vIA98eLtX8u6888e/fc+pR7z8qjTsVm4NhqDm0UoTkSN1YwpGaXKmFKw0c"
    "oQ2zIu7vSYt7L3/Vwn/49T+dcYXvOeGp193zjf5CeEb9hacYDBH3eWwykQjGR8dwzHHH6Kv/"
    "+R9LH/uHa7OFiYJwHDfaZOyY06lEwXPcGniq+wUACoKml7xx4iGlQKhNTHeT2jfwOc+dqAdB"
    "FgzBzOQnE9i19amODReMPLfHT6y86rtbv7dqUe6XV27q/cmt71r/KQD+Y3vzC3+7d3zpwfFq"
    "TzkwuZq2CQBwiWtJT433tGQPnrykdd+ZR+f6AFS27hldeulXt3x4V9/oRQZOQve/YGt9zwvh"
    "erDWIptNV9JJ98VFvaesvOYT1xQ+dc0nsvt275Mdne2BtZZrtbonRNRGY4aAoCaliE3npYZ5"
    "ChNFautsN1pbXxszqxGycGH39j17D5xirfWi1hWxNpY2/+D73adf9bHd92/e1fvHgfJbrvrh"
    "UxfnMv4zizvTW49f1PKH16/qevbYnsxjAGoAdNN8kr/zULH1N88NL/z3zXvO3DtS2jiar6zT"
    "kIpDDYaxxd//RsAakONAEmP/vr70G9960YrLrnhX8eNXfzS7d/celW1tQa1eV9Ro8IJIKREm"
    "U/7wyEh+aRTN7KQLnAWLMwNKOeh78YBaeczampTN81FTKvDc832vEWLqM7ZMfiLBzz/9bMvC"
    "e+8onXzmRQcfffQPCzLZpBgtq3XjtfK67QdK+P6WfdqVsiClLEqBIBqSYFdrkw6NzhqWjgXB"
    "6ihUclg1cH1R3PZrUT+0B24qi0qpBGstrvrYNeW1x60Nr37PB1pGh0dEJptFEIQQQgjCVOS0"
    "llWhWOmeaplPGnIcBps8Y1wyYteOnaqlrdV2ze/mMAxnZUtCEs8cj7GWKZlJ8cM/+cWCcPuD"
    "+pRTjjlULtcRlgpsq0VjqyU2gVHVusmVa3pxoWJWFCp6RbmuF9dC3a5D49h6hW2tbGy1bK3W"
    "DDchS888RpUdj0Ml0hgdHsH8BT3myzd/LZ9IJvnqd3+wNT+RF+lsBtoYZDIpLaWYnvWAKAx1"
    "YnbGB0g/s+QsIvlqwEZIYMy10eFRWrZ8me09ulc/uvlRJ51NR7gd0HAbsycNozqAlOvwrse3"
    "tfZkZH79a88YHRwrp2rVqgMGsbXM1sBqzaxDbro2EiayWguWkiyDytt/g8rTj6BS0wiDAG9+"
    "+1uq7/7g31d+dttPEjd/7dvJdCYN5agIWbYWm1574nD/wKhfDwIhaCrIzWjjMZEQDH6Ccj2v"
    "uYGEcy1zaIiEDEON+fM7AimEHRoe975y81cnPnXNJ7N9+/fLbCYNrQ1qYcQE30UUXmYAqgyG"
    "kIIrxTKt3XjcWHrjJhwMkjnXkYDVU5MjPBNrJiAGYsORfpS3b8bE88/AkMIJJ58Yvu3yt1dG"
    "hofFTV/6RnpsdIxaWltgjJnmvoyxEX5w2F7GVGNEJjLLpjQgTq+klMwADQ+OyNGRMXn1P3+o"
    "9ND9D3pj4yWC8nD0AsBzCP3jBNehyUkQBiClYNd1WIdGeAkfA339iYHt2xLID8FCgFwf5LiA"
    "cCJ4S0iABJgBW69DDx1A8anNGHrkHpQGDmHdSSeHH7z2qvKGkzeEP/ruD5O33fKjBAlBqVQS"
    "xthZcT1Ki/8kxsdEUgD8hJosBhvuWEkUiiXFDLS0t+LhBx52cx1t9ovf+lr+O1/4ZObj5+1R"
    "x69KwpUCtzzI+OgtDKcB1HLEDOUorgchrLXwkj6DmWr7n0Ot73nIVBaypR0y3QrpJaLpzrAO"
    "XRxHefAQSsODSKeTOOWM04LzL76g5nku3/Pzu/yH//9DHjOjrb0tKq2tnRMTZRzhmEOsgXNG"
    "gQiQiEZM2nKt+MXtP/dHJur08+u7bK1gzZVfLwuH8/TV/0nYP+zixl8AuTSgDcNYplK5JqWI"
    "pMo2QmBFTCyCGszgfuhDexGGIer1AGEYwk8ksGzl0frUt10cbDj5xKBULIpf3X2f99uHHvGC"
    "eoBsSwYAxVI/Uir/9EjxNFiciNhaJs/zAgCo1wPXWkYi24a9Tz7gVQ4Y/PTAG2s/uGare8dv"
    "W/i2x5K4cMMB8S/fC1EwAiRVBH8JARObuW3gAiaq/LQxk7+3avWK2srVR4etXV1q3fpjA6kk"
    "dj29Q/3bv3wp88Ifn5cAIZ1JwfcTiIYuGK/ciDFN5QEU5wbWRh0ra4xqVHxRAmhhZAqJFOOF"
    "rff6n9mh0dF7SvimVxsO6jn6u0+cVT/47JPO4NCwzE8URK1aQxgExGA4jgvlKM5k0tyWy9nu"
    "Bd1m3vxus2DhApNtabGlQlE8u3MXbvnmd1Mv/PF5VS6VkUgmkG3JojGUyWwP69Sikmwy8z0y"
    "8kVUzSjEM1TasOhdunDnyOj4/Hyh3CYlxdPXgKuAgTHGF3/G+NL7Pdx0j4+F7lNOqhrig99a"
    "YkRXn1y38fiwpbWl7vo+lBLc6GxTlB+gHoRULhRoeGhE9h/sl9u2bHX37d2nxkfHSGsDz3Ph"
    "J3zk2nNxq2wKN7TWNs0jzDl0RRHmL3DkA6tNqXBU0wt7sH94mTHamdlwNBZoSQI3/pLQN8J4"
    "xyZGvuTgDZ/1sPXZQ1LwbYk74wzSi/B/dl0XIEIYBNBaU71WRxCEsNaASMBxFFzPRTqTmWQS"
    "s22y8Sni167urT6/u8+PxnKmH74IQ4OjFnSOKCnsvv0DXY6jmJnpcIMezR6Ecote93kh1EfY"
    "hoYZMcj1ElgcARPliCHMQNIDUn6EsjYGPhvQFttoAFLEs5dCiGYEmI2xdETzxQwoR7LRhua6"
    "21pGMunXBIFL5VpCHGay3xiLtpZMGGrNlVroCuJvKsFiuBkJbpphnTnTCstAW3oy2IA5YsbM"
    "OSEiAinRFJcaOGck5Xo9JN93j8ChRfl8GJpY8rPb2BF+WfMbiND0vfOMDpdAqVJVzGyEkGA2"
    "wwLC7oq8hxDN9f2MRlP0LI4yP2sJ1hKYDzPUyg3IpBlDYHiuYze95oThIxuLpkanao49YbKq"
    "lyJusszaO02izZO4hWFiZhGPWe8UtbrcBrbDURcCs6DTaPTN4Ji1vXuWLV1wMAgNiIiPaK4f"
    "04ulxpGW0fG8S6A/+6zBXM8X9NLPYQZ8z7WO68SoOIEEMZEUzLYYAo8SALQvPuc2IdSlbEMz"
    "HSOIz2Ax4DhKa60l/wWHh3hG6hIEGq6rXmYYj+aYW1rS9Wq15oShEdPPcURJUzaTNMZYlCs1"
    "GWMBhoQjwPre4X33nRfjyfg6uNFjpCYcbaoHL4hoyeKeCWsYR3oWACA2BmhryY62pFN5a4FQ"
    "R2M3zZPkR35OoLn92UCBy57WVsycTOf4+0KxIsuVupw+1ifIEn09RmIukZWJX+5NtvauJ+mu"
    "AVuNaIwC6VTCGGNFvD+qVgNlrJV0+N5804rmEIwxDkBUKtecV524diiR9PXg8LivHMnMoJ75"
    "nYcqlWrSRnNTR3pmonFeZkon57in0VyNtdmQcCVz+ODovns/DlwnBLCGAZB15JVszSAJqQgw"
    "1jKOXdNbdl0nguctU6Vad4hmoiqH69FH3t9P+NXu+R2Drqvs/oOD6ZGxicTU8BWhVK66XZ25"
    "vTbu8BwRB2jus0vTTopM+54NCSmZbQFC/t2Muik6MNmx5LwzSIj7iOGztVobo/6S8zwvdVIs"
    "k07Wx8YLnoxb4zzH+ZGXm+FrbaCknBHFWZMQCiBjLV8w8uJddwPXCeDTzXO0ERPmLTp3Eyt1"
    "KyC6waGJ3ad4JTZnmacI51f4+CwhhvNbwvHxojLWxgA/EKm9HWcyl43sufuuBq0NNDZ+7WTg"
    "ElnO/2JPOrPyDha8lIRaTUKJaOKGLQg2bq//RSs+rxsteoVXdH6Cuzpag2KpKi0ghHQECSUA"
    "vt9avmR0312PNhP/EkX11A0dy950LpF5DxivIVAOJPDX/gpDDaUEYDlPgjaD+NtDu+/8xUza"
    "cHhU4ToBfHryuHn3kosXG9InAbwWwDyA/0o5QSwEDTGLXdDi8aH9d+yZovM6Aj496/j8fwIn"
    "ILDS6XQ0PgAAAABJRU5ErkJggg=="
)

# ----------------------------------------------------------------------
# CONFIG - same numbers as the web edition
# ----------------------------------------------------------------------
WIDTH, HEIGHT = 960, 600         # play field, pixels (before UI scale)
TICK_MS = 16                     # frame timer (~60 fps)
PHYS_DT = 1.0 / 120.0            # physics step (2 substeps per frame)
POWER_MIN, POWER_MAX = 40.0, 240.0   # launch speed range, px/s
AIM_SCALE = 0.9                  # drag pixels -> launch speed
BURN_CAP_LEN = 95.0              # burn drag length cap, px
BURN_SCALE = 1.15                # drag pixels -> burn delta-v
BURN_MIN_DV = 7.0                # smaller drags don't count as a burn
DOCK_RADIUS = 27                 # station docking ring radius, px
CORE_RADIUS = 19                 # data core pickup distance, px
FUEL_RADIUS = 19                 # fuel canister pickup distance, px
FUEL_MAX = 8                     # fuel canisters per level
STARTS_MAX = 4                   # start pads per level
DOCKS_MAX = 4                    # docks per level
# Probe modes: "seq" launches one probe at a time (the next probe
# waits on its pad until the one before it docks or is lost);
# "sim" launches all probes together and the player switches
# between the flying ones. A level with one probe plays the same
# either way.
PROBE_MODE_SEQ = "seq"
PROBE_MODE_SIM = "sim"
SHAPE_MAX_PTS = 12               # vertices per custom-shaped planet
SHAPE_MIN_AREA = 25.0            # px^2 - a smaller shape is a sliver
# Orbytes per campaign win: stars set the value and later missions
# pay more, so the easiest missions can't be farmed for full price.
# 3-star base per block of 10 missions: 2/3/5/7/9/12; 2 stars pay
# half, 1 star a quarter (at least 1). Introduction missions
# (lv["intro"]) pay half of the table. A full 3-star playthrough
# pays 301 total. Replays pay the same table.
ORBYTES_BASE = (2, 3, 5, 7, 9, 12)
# Lifetime counters shown on the Stats page, all ints >= 0.
STAT_KEYS = ("flights", "wins", "crashes", "lost", "timeouts", "cores",
             "burns", "orbytes_earned", "orbytes_spent")
COLOR_COST = 100                 # orbytes per probe color
TRAIL_COST = 50                  # orbytes per trail color
PARTICLE_COST = 25               # orbytes per particle color
SHAPE_COST = 200                 # orbytes per probe shape
CREATE_LEVEL_COST = 200          # orbytes to create (save) a new custom level
IMPORT_LEVEL_COST = 200          # orbytes to import a shared level code/file
DELETE_LEVEL_REFUND = 100        # orbytes refunded when a custom level is deleted
LEVEL_NAME_MAX = 60              # longest a custom level name can be


def orbytes_for_win(level_i, stars):
    """Orbytes earned for winning campaign mission level_i with stars
    (1-3). Introduction missions (lv["intro"]) pay half."""
    block = min(max(level_i, 0) // 10, 5)
    base = ORBYTES_BASE[block]
    if stars >= 3:
        amt = base
    elif stars == 2:
        amt = max(1, base // 2)
    else:
        amt = max(1, base // 4)
    if 0 <= level_i < len(LEVELS) and LEVELS[level_i].get("intro"):
        amt = max(1, amt // 2)
    return amt
CRASH_PAD = 3                    # crash if within planet radius + this
LOST_MARGIN = 70                 # px beyond the field = lost
FLIGHT_TIMEOUT = 25.0            # seconds; longer flights end the run
GRAV_SOFT = 400.0                # gravity softening (mu / (d^2 + 400))
GRAV_K = 450.0                   # gravity scales with size and mass: mu = GRAV_K * radius^2 * mass
# The trail is one point per 60 Hz tick, so 1500 holds a whole flight
# up to the 25 s timeout; the old 900 cut the first seconds off slow
# runs and their ghosts started mid-flight.
TRAIL_MAX = 1500
WORMHOLE_RADIUS = 17             # teleport trigger distance, px
PAD_RADIUS = 12                  # start pad drawn radius, px
# Resizable objects: an optional per-instance "r" on cores, fuel,
# wormholes, docks and pads. Bounds for the editor wheel, the Size
# box, and share-code validation.
CORE_R_MIN, CORE_R_MAX = 5, 100
FUEL_R_MIN, FUEL_R_MAX = 5, 100
WORMHOLE_R_MIN, WORMHOLE_R_MAX = 5, 60
DOCK_R_MIN, DOCK_R_MAX = 10, 100
PAD_R_MIN, PAD_R_MAX = 5, 60
PLANET_R_MIN, PLANET_R_MAX = 12, 100
# Planet mass: an optional per-planet gravity multiplier
# (0.1..10.0, 1.0 = normal). It scales how hard a planet pulls
# - or pushes, for a repulsor - without changing how big it
# looks. Stored on the planet dict as "mass", omitted when 1.0.
MASS_MIN, MASS_MAX = 0.1, 10.0
MASS_DEFAULT = 1.0
WORMHOLE_COOLDOWN = 0.6          # seconds before another teleport
FLYBY_RANGE = 14.0               # surface distance that counts as a flyby
SCALE_MIN, SCALE_MAX = 1.0, 2.0   # window/text scale range (typeable, hundredths)

if getattr(sys, "frozen", False):   # running as a PyInstaller .exe
    _BASE_DIR = os.path.dirname(sys.executable)
else:
    _BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_FILE = os.path.join(_BASE_DIR, "orbital_save.json")

COLORS = {
    "bg": "#070b16",
    "probe": "#ffd75e",
    "trail": "#3d5a80",
    "predict": "#8ecae6",
    "station": "#ffc93c",
    "core": "#4ef0e0",
    "text": "#dbe7ff",
    "dim": "#5c6f94",
    "danger": "#ff5d5d",
    "ok": "#7bf1a8",
    "ghost": "#33507a",
    "warp": "#b388ff",
}

PLANET_COLORS = ["#3a9ad9", "#e08a3c", "#2ec4a6", "#c65b7a", "#7a6fd0",
                 "#d96c4f", "#c9a227", "#8fa8c8"]

# Probe colors for the shop: rainbow order, then light and dark.
# The default probe (COLORS["probe"], gold) is free and not listed.
PROBE_COLORS = [("Red", "#ff5252"), ("Orange", "#ff9a3c"),
                ("Yellow", "#ffea00"), ("Green", "#4ade80"),
                ("Blue", "#4da3ff"), ("Purple", "#b388ff"),
                ("Light", "#f5f5f5"), ("Dark", "#333340")]
PROBE_COLOR_HEX = {name: hexv for name, hexv in PROBE_COLORS}

# Probe shapes for the shop: the default Circle is free and not
# listed; the other seven cost SHAPE_COST orbytes each. A shape is
# a player setting, not level data - it never goes into share codes.
PROBE_SHAPES = ["Circle", "Triangle", "Square", "Diamond",
                "Pentagon", "Hexagon", "Star", "Arrow"]

# The shaped probe holds its last facing below this speed, so it
# never jitters or flips at an apogee, while paused, or after a win.
FACING_MIN_SPEED = 5.0
# A correction burn is a deliberate change of direction: after
# one, the probe faces its new velocity down to this crawl
# speed, so a burn that leaves it creeping below
# FACING_MIN_SPEED still points along its trajectory instead of
# keeping the old facing while it creeps off in its new
# direction. Below this the probe is effectively stopped and
# any facing is arbitrary, so the old one stands; the per-tick
# FACING_MIN_SPEED hold still governs every other slowdown
# (gravity drift, near-stop wobble), so the shape never jitters.
FACING_BURN_MIN_SPEED = 1.0


def probe_shape_points(shape, cx, cy, r=6.0, angle_deg=None):
    """Polygon points for a probe shape, centred on (cx, cy):
    flat [x0, y0, x1, y1, ...] in field coords, rounded to 1
    decimal. Returns None for "Circle" - the default probe stays
    a true oval, not a many-sided polygon. Unknown names read as
    the default too. angle_deg is the direction the shape faces,
    in screen coords (0 = right, positive = clockwise on
    screen): Arrow's tip already points right, every other
    shape's tip points up, so they rotate by angle_deg + 90.
    None means the canonical orientation (tip-up shapes point
    up, Arrow points right) - the Rewards preview's static
    display, which never rotates."""
    if shape == "Triangle":
        pts = [(0, -r), (0.9 * r, 0.75 * r), (-0.9 * r, 0.75 * r)]
    elif shape == "Square":
        pts = [(-r, -r), (r, -r), (r, r), (-r, r)]
    elif shape == "Diamond":
        pts = [(0, -r), (r, 0), (0, r), (-r, 0)]
    elif shape == "Pentagon":
        pts = [(r * math.cos(-math.pi / 2 + i * 2 * math.pi / 5),
                r * math.sin(-math.pi / 2 + i * 2 * math.pi / 5))
               for i in range(5)]
    elif shape == "Hexagon":
        pts = [(r * math.cos(-math.pi / 2 + i * math.pi / 3),
                r * math.sin(-math.pi / 2 + i * math.pi / 3))
               for i in range(6)]
    elif shape == "Star":
        pts = []
        for i in range(10):
            rr = r if i % 2 == 0 else 0.45 * r
            a = -math.pi / 2 + i * math.pi / 5
            pts.append((rr * math.cos(a), rr * math.sin(a)))
    elif shape == "Arrow":
        # an arrowhead pointing right, down the usual line of flight
        pts = [(r, 0), (-0.5 * r, -0.8 * r), (-0.15 * r, 0),
               (-0.5 * r, 0.8 * r)]
    else:
        return None
    if angle_deg is not None:
        # face angle_deg: Arrow rotates by it directly, tip-up
        # shapes by angle_deg + 90 (their tip starts at -90)
        rot = math.radians(angle_deg if shape == "Arrow"
                           else angle_deg + 90.0)
        cos_r, sin_r = math.cos(rot), math.sin(rot)
        pts = [(dx * cos_r - dy * sin_r, dx * sin_r + dy * cos_r)
               for dx, dy in pts]
    return [round(v, 1) for pt in pts for v in (cx + pt[0], cy + pt[1])]

# Achievements: (key, title, description). Chapter sweeps cover
# missions 1-10, 11-20, 21-30, 31-40, 41-50.
ACHIEVEMENTS = [
    ("under_par", "Under Par",
     "Win a mission using fewer burns than its par."),
    ("triple_flyby", "Triple Flyby",
     "Skim 3 planets in a single flight and dock."),
    ("chapter_1", "Chapter 1 Sweep", "Earn 3 stars on missions 1-10."),
    ("chapter_2", "Chapter 2 Sweep", "Earn 3 stars on missions 11-20."),
    ("chapter_3", "Chapter 3 Sweep", "Earn 3 stars on missions 21-30."),
    ("chapter_4", "Chapter 4 Sweep", "Earn 3 stars on missions 31-40."),
    ("chapter_5", "Chapter 5 Sweep", "Earn 3 stars on missions 41-50."),
    ("chapter_6", "Chapter 6 Sweep", "Earn 3 stars on missions 51-60."),
    ("campaign", "Campaign Complete",
     "Dock on all {n} campaign missions."),
]
ACHIEVEMENT_TITLES = {k: t for k, t, _d in ACHIEVEMENTS}


def _blend(hex_color, hex_target, frac):
    """Blend two #rrggbb colors; frac 0 -> color, 1 -> target."""
    def parts(h):
        return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    a, b = parts(hex_color), parts(hex_target)
    return "#%02x%02x%02x" % tuple(
        round(a[i] + (b[i] - a[i]) * frac) for i in range(3))


# Particle fade palette for the crash burst: 4 shades from full
# color toward the background. Every other burst family tints from
# the chosen particle color instead (see _particle_shades).
PARTICLE_SHADES = {
    "danger": [_blend("#ff5d5d", COLORS["bg"], f)
               for f in (0.0, 0.35, 0.65, 0.88)]
}

# ----------------------------------------------------------------------
# LEVELS - mission layouts.
# planets: (x, y, radius, gravity mu, color, label) for fixed planets,
# or a dict {"x","y","r","color","label","orbit":{...}} for a planet
# moving on a circular orbit around (cx, cy).
# Gravity rule: bigger planets pull harder - mu is always GRAV_K * radius^2,
# enforced in load_level; the mu values below are written to match.
# wormholes: (ax, ay, bx, by) pairs - fly into one end, exit the other.
# ----------------------------------------------------------------------
LEVELS = [
    {"name": "First Light", "intro": True,
     "sub": "Bend around the planet and dock - don't fly straight through it.",
     "start": (90, 300), "target": (870, 300), "par": 1, "max_burns": 3,
     "planets": [(480, 300, 30, 405000, "#3a9ad9", "Kepler")],
     "cores": [(480, 165), (665, 235)]},
    {"name": "Twin Pull", "intro": True,
     "sub": "Two planets tug in turn. Ride the S-curve from low-left to high-right.",
     "start": (90, 470), "target": (870, 130), "par": 2, "max_burns": 4,
     "planets": [(335, 305, 24, 259200, "#e08a3c", "A"),
                 (625, 295, 24, 259200, "#3a9ad9", "B")],
     "cores": [(305, 406), (493, 297), (705, 195)]},
    {"name": "The Gate", "intro": True,
     "sub": "Thread between the twin planets. The gap is safe - the surfaces aren't.",
     "start": (80, 300), "target": (880, 300), "par": 1, "max_burns": 3,
     "planets": [(480, 172, 26, 304200, "#c65b7a", "North"),
                 (480, 428, 26, 304200, "#c65b7a", "South")],
     "cores": [(233, 173), (460, 77), (700, 158)]},
    {"name": "Heavy Heart",
     "sub": "One massive world in the middle. Use its pull - or be swallowed by it.",
     "start": (90, 115), "target": (870, 485), "par": 2, "max_burns": 4,
     "planets": [(480, 300, 44, 871200, "#7a6fd0", "Heavy")],
     "cores": [(389, 138), (696, 286)]},
    {"name": "S-Curve", "intro": True,
     "sub": "Low planet, high planet. Two opposite bends in one flight.",
     "start": (80, 505), "target": (880, 95), "par": 2, "max_burns": 4,
     "planets": [(320, 170, 26, 304200, "#2ec4a6", "Low"),
                 (640, 430, 26, 304200, "#e08a3c", "High")],
     "cores": [(151, 282), (360, 66), (627, 54)]},
    {"name": "The Well", "intro": True,
     "sub": "Drop from the top, swing between two wells, and climb out to the dock.",
     "start": (480, 65), "target": (480, 535), "par": 2, "max_burns": 5,
     "planets": [(235, 300, 28, 352800, "#3a9ad9", "West"),
                 (725, 300, 28, 352800, "#e08a3c", "East")],
     "cores": [(298, 163), (267, 409)]},
    {"name": "Crossfire", "intro": True,
     "sub": "Four planets, one corridor. Small burns beat big ones here.",
     "start": (75, 300), "target": (885, 300), "par": 3, "max_burns": 5,
     "planets": [(300, 155, 22, 217800, "#c65b7a", "1"),
                 (300, 445, 22, 217800, "#3a9ad9", "2"),
                 (660, 155, 22, 217800, "#3a9ad9", "3"),
                 (660, 445, 22, 217800, "#c65b7a", "4")],
     "cores": [(480, 300), (480, 150), (480, 450)]},
    {"name": "Homecoming",
     "sub": "The full run: three worlds in a row. Chain the slingshots and come home.",
     "start": (70, 300), "target": (890, 300), "par": 3, "max_burns": 5,
     "planets": [(295, 300, 24, 259200, "#2ec4a6", "I"),
                 (480, 205, 20, 180000, "#e08a3c", "II"),
                 (665, 395, 24, 259200, "#3a9ad9", "III")],
     "cores": [(385, 205), (575, 395), (780, 300)]},
    {"name": "The Loop", "intro": True, "sub": "Out, around the giant, and home again.",
     "start": (100, 130), "target": (100, 470),
     "par": 2, "max_burns": 4,
     "planets": [(470, 300, 42, 793800, "#7a6fd0", "Loop")],
     "cores": [(61, 209), (44, 294), (49, 379)]},
    {"name": "Thread the Needle", "intro": True, "sub": "A narrow gap of daylight. Fly it straight.",
     "start": (70, 300), "target": (890, 300),
     "par": 2, "max_burns": 4,
     "planets": [(480, 242, 28, 352800, "#2ec4a6", "A"), (480, 358, 28, 352800, "#3a9ad9", "B")],
     "cores": [(214, 131), (462, 35), (719, 112)]},
    {"name": "Long Haul", "sub": "Weak gravity, long road. One patient launch.",
     "start": (60, 545), "target": (900, 55),
     "par": 2, "max_burns": 4,
     "planets": [(480, 300, 18, 145800, "#8fa8c8", "Far")],
     "cores": [(194, 358), (387, 171), (642, 81)]},
    {"name": "Slalom", "sub": "Three gates, three bends. Weave the staircase.",
     "start": (70, 140), "target": (890, 460),
     "par": 2, "max_burns": 4,
     "planets": [(300, 430, 24, 259200, "#2ec4a6", "S1"), (480, 170, 24, 259200, "#e08a3c", "S2"), (660, 430, 24, 259200, "#3a9ad9", "S3")],
     "cores": [(147, 359), (360, 549), (629, 575)]},
    {"name": "Twin Suns", "sub": "Two heavies side by side. Split them or swing wide.",
     "start": (80, 520), "target": (880, 80),
     "par": 2, "max_burns": 4,
     "planets": [(405, 300, 30, 405000, "#e08a3c", "Sun A"), (555, 300, 30, 405000, "#c9a227", "Sun B")],
     "cores": [(196, 295), (391, 123), (657, 66)]},
    {"name": "Low Orbit", "sub": "Skim the giant's sky and fall home.",
     "start": (90, 110), "target": (870, 110),
     "par": 2, "max_burns": 4,
     "planets": [(480, 360, 62, 1729800, "#d96c4f", "Giant")],
     "cores": [(198, 253), (452, 441), (701, 319)]},
    {"name": "Crosswind", "intro": True, "sub": "Four pulls at once in the corridor. Hold the middle.",
     "start": (70, 300), "target": (890, 300),
     "par": 2, "max_burns": 4,
     "planets": [(320, 195, 22, 217800, "#2ec4a6", "N1"), (320, 405, 22, 217800, "#e08a3c", "S1"), (640, 195, 22, 217800, "#3a9ad9", "N2"), (640, 405, 22, 217800, "#7a6fd0", "S2")],
     "cores": [(240, 418), (471, 463), (700, 420)]},
    {"name": "The Gauntlet", "intro": True, "sub": "Everything you have learned, five planets deep.",
     "start": (60, 300), "target": (900, 300),
     "par": 3, "max_burns": 5,
     "planets": [(250, 180, 20, 180000, "#2ec4a6", "G1"), (400, 430, 26, 304200, "#e08a3c", "G2"), (560, 160, 20, 180000, "#3a9ad9", "G3"), (700, 420, 26, 304200, "#7a6fd0", "G4"), (820, 240, 18, 145800, "#d94f8a", "G5")],
     "cores": [(206, 469), (446, 574), (713, 534)]},
    {"name": "Drift", "sub": "The planet won't sit still. Time your launch.",
     "start": (80, 300), "target": (880, 300),
     "par": 2, "max_burns": 4,
     "planets": [{"x": 480, "y": 180, "r": 30, "color": "#3a9ad9",
                  "label": "Drift",
                  "orbit": {"cx": 480, "cy": 300, "radius": 120,
                            "speed": 0.224, "phase": -1.5708}}],
     "cores": [(309, 277), (509, 263), (710, 268)]},
    {"name": "The Shortcut", "sub": "A wormhole jumps the wall. Mind the exit speed.",
     "start": (70, 300), "target": (890, 300),
     "par": 2, "max_burns": 4,
     "planets": [(480, 300, 26, 304200, "#c65b7a", "Block")],
     "wormholes": [(300, 150, 660, 450)],
     "cores": [(192, 214), (699, 430), (785, 369)]},
    {"name": "Patrol", "sub": "Twin planets on patrol. Cross between their passes.",
     "start": (70, 120), "target": (890, 480),
     "par": 2, "max_burns": 4,
     "planets": [{"x": 590, "y": 300, "r": 22, "color": "#2ec4a6",
                  "label": "P1",
                  "orbit": {"cx": 480, "cy": 300, "radius": 110,
                            "speed": 0.26, "phase": 0.0}},
                 {"x": 370, "y": 300, "r": 22, "color": "#e08a3c",
                  "label": "P2",
                  "orbit": {"cx": 480, "cy": 300, "radius": 110,
                            "speed": 0.26, "phase": 3.14159}}],
     "cores": [(251, 312), (466, 447), (705, 494)]},
    {"name": "Crossing", "sub": "A drifting world, a wormhole, and a long way home.",
     "start": (60, 540), "target": (900, 60),
     "par": 3, "max_burns": 5,
     "planets": [(480, 300, 24, 259200, "#3a9ad9", "Mid"),
                 {"x": 250, "y": 120, "r": 20, "color": "#d94f8a",
                  "label": "Rogue",
                  "orbit": {"cx": 250, "cy": 180, "radius": 60,
                            "speed": 0.3, "phase": 0.0}}],
     "wormholes": [(150, 520, 760, 120)],
     "cores": [(315, 425), (532, 316), (725, 178)]},
    {"name": "Ricochet", "sub": "Bank it off both planets.",
     "start": (70, 520), "target": (890, 80),
     "par": 2, "max_burns": 4,
     "planets": [(350, 380, 30, 405000, "#3a9ad9", "Bank A"),
                 (640, 220, 30, 405000, "#e08a3c", "Bank B")],
     "cores": [(316, 564), (583, 494), (798, 322)]},
    {"name": "The Spiral", "sub": "Fall around the big one.",
     "start": (80, 80), "target": (880, 520),
     "par": 2, "max_burns": 4,
     "planets": [(480, 300, 40, 720000, "#2ec4a6", "Maelstrom"),
                 (250, 480, 20, 180000, "#3a9ad9", "Eddy"),
                 (710, 120, 20, 180000, "#e08a3c", "Drift")],
     "cores": [(321, 32), (601, 49), (820, 256)]},
    {"name": "Pinball", "intro": True, "sub": "Four bumpers, one lane.",
     "start": (60, 300), "target": (900, 300),
     "par": 2, "max_burns": 4,
     "planets": [(280, 200, 22, 217800, "#3a9ad9", "B1"),
                 (480, 400, 22, 217800, "#e08a3c", "B2"),
                 (680, 200, 22, 217800, "#2ec4a6", "B3"),
                 (480, 120, 18, 145800, "#c65b7a", "B4")],
     "cores": [(221, 115), (482, 32), (743, 106)]},
    {"name": "Deep Field", "sub": "Small planets, long way home.",
     "start": (60, 90), "target": (900, 510),
     "par": 2, "max_burns": 4,
     "planets": [(300, 300, 18, 145800, "#3a9ad9", "Pebble"),
                 (550, 180, 18, 145800, "#e08a3c", "Grain"),
                 (700, 420, 18, 145800, "#2ec4a6", "Speck")],
     "cores": [(288, 42), (557, 66), (779, 254)]},
    {"name": "Bouncer", "intro": True, "sub": "New planet type: REPULSORS (orange dashed rings) push instead of pull. Thread the gate.",
     "start": (70, 300), "target": (890, 300),
     "par": 2, "max_burns": 4,
     "planets": [{"x": 480, "y": 180, "r": 26, "color": "#e08a3c",
                  "label": "Post N", "repel": True},
                 {"x": 480, "y": 420, "r": 26, "color": "#e08a3c",
                  "label": "Post S", "repel": True}],
     "cores": [(283, 262), (479, 228), (675, 248)]},
    {"name": "The Anvil", "sub": "One huge planet. Everything bends.",
     "start": (70, 300), "target": (890, 300),
     "par": 2, "max_burns": 4,
     "planets": [(520, 300, 44, 871200, "#c65b7a", "Anvil")],
     "cores": [(206, 140), (436, 37), (705, 93)]},
    {"name": "Crosshairs", "sub": "Through the cross, on the diagonal.",
     "start": (70, 90), "target": (890, 510),
     "par": 2, "max_burns": 4,
     "planets": [(480, 300, 24, 259200, "#3a9ad9", "Heart"),
                 (480, 110, 20, 180000, "#e08a3c", "North"),
                 (480, 490, 20, 180000, "#2ec4a6", "South"),
                 (290, 300, 20, 180000, "#c65b7a", "West"),
                 (670, 300, 20, 180000, "#3a9ad9", "East")],
     "cores": [(154, 316), (348, 514), (630, 568)]},
    {"name": "Undertow", "sub": "The gate is blocked. Take the wormhole.",
     "start": (70, 90), "target": (890, 510),
     "par": 2, "max_burns": 4,
     "planets": [{"x": 480, "y": 300, "r": 34, "color": "#e08a3c",
                  "label": "Block", "repel": True}],
     "wormholes": [(200, 510, 760, 90)],
     "cores": [(133, 288), (187, 466), (819, 286)]},
    {"name": "The Pendulum", "sub": "Time the swing.",
     "start": (70, 300), "target": (890, 300),
     "par": 3, "max_burns": 5,
     "planets": [{"x": 480, "y": 300, "r": 22, "color": "#3a9ad9",
                  "label": "Pivot"},
                 {"x": 480, "y": 150, "r": 20, "color": "#e08a3c",
                  "label": "Bob",
                  "orbit": {"cx": 480, "cy": 300, "radius": 150,
                            "speed": 0.3, "phase": -1.5708}}],
     "cores": [(245, 123), (495, 38), (723, 119)]},
    {"name": "Final Approach", "sub": "Everything at once. Good luck, pilot.",
     "start": (60, 60), "target": (900, 540),
     "par": 3, "max_burns": 5,
     "planets": [{"x": 300, "y": 300, "r": 26, "color": "#3a9ad9",
                  "label": "Anchor"},
                 {"x": 700, "y": 180, "r": 24, "color": "#d95f4b",
                  "label": "Bumper", "repel": True},
                 {"x": 560, "y": 295, "r": 18, "color": "#2ec4a6",
                  "label": "Runner",
                  "orbit": {"cx": 560, "cy": 380, "radius": 85,
                            "speed": 0.35, "phase": -1.5708}}],
     "wormholes": [(120, 540, 830, 70)],
     "cores": [(86, 289), (117, 499), (871, 289)]},
    {"name": "Patrol Line", "intro": True, "sub": "New: PATH planets patrol a route instead of circling - a straight line, or a custom path. Time your launch.",
     "start": (60, 520), "target": (900, 80),
     "par": 3, "max_burns": 5,
     "planets": [{"x": 200, "y": 380, "r": 22, "color": "#3a9ad9",
                  "label": "Patrol",
                  "path": {"pts": [[200, 380], [760, 380]],
                           "speed": 60.0, "phase": 0.0}},
                 {"x": 150, "y": 150, "r": 18, "color": "#2ec4a6",
                  "label": "Weaver",
                  "path": {"pts": [[150, 150], [350, 90], [570, 230]],
                           "speed": 45.0, "phase": 0.0}},
                 (480, 120, 22, 217800, "#e08a3c", "North")],
     "cores": [(277, 499), (519, 424), (717, 269)]},
    {"name": 'The Gatekeeper', "sub": 'A path planet patrols the corridor up and down. Slip through when the gate is open.',
     "start": (70, 300), "target": (890, 300),
     "planets": [
        {'x': 480, 'y': 120, 'r': 24, 'mu': 259200, 'color': '#3a9ad9', 'label': 'Gatekeeper', 'path': {'pts': [[480, 120], [480, 480]], 'speed': 55.0, 'phase': 0.0}},
        (300, 130, 20, 180000, '#e08a3c', 'North'),
        (660, 470, 20, 180000, '#c65b7a', 'South'),
     ],
     "par": 2, "max_burns": 4,
     "cores": [(238, 284), (437, 249), (657, 258)]},
    {"name": 'Zigzag', "sub": 'One planet runs a zigzag route across the middle. Read its pattern, then thread past it.',
     "start": (60, 80), "target": (900, 520),
     "planets": [
        {'x': 250, 'y': 300, 'r': 20, 'mu': 180000, 'color': '#7a6fd0', 'label': 'Zigzag', 'path': {'pts': [[250, 300], [400, 180], [550, 420], [700, 260]], 'speed': 50.0, 'phase': 0.0}},
        (480, 90, 18, 145800, '#2ec4a6', 'Top'),
        (200, 480, 22, 217800, '#d96c4f', 'Low'),
     ],
     "par": 3, "max_burns": 5,
     "cores": [(253, 202), (459, 332), (673, 443)]},
    {"name": 'Cross Traffic', "sub": 'Westbound loops the upper field while Southbound runs down. Mind the crossing.',
     "start": (80, 520), "target": (880, 90),
     "planets": [
        {'x': 450, 'y': 200, 'r': 20, 'color': '#e08a3c', 'label': 'Westbound', 'orbit': {'cx': 300, 'cy': 200, 'radius': 150, 'speed': 0.3, 'phase': 0.0}},
        {'x': 620, 'y': 90, 'r': 20, 'mu': 180000, 'color': '#c65b7a', 'label': 'Southbound', 'path': {'pts': [[620, 90], [620, 510]], 'speed': 84.0, 'phase': 0.0}},
        (330, 420, 24, 259200, '#3a9ad9', 'Anchor'),
     ],
     "par": 3, "max_burns": 5,
     "cores": [(295, 472), (506, 369), (695, 245)]},
    {"name": 'The Long Patrol', "sub": 'A heavy hauler circles the hub while a fast scout sweeps the bottom. Two clocks to beat.',
     "start": (60, 300), "target": (905, 300),
     "planets": [
        {'x': 640, 'y': 300, 'r': 28, 'color': '#d96c4f', 'label': 'Hauler', 'orbit': {'cx': 480, 'cy': 300, 'radius': 160, 'speed': 0.2, 'phase': 0.0}},
        {'x': 150, 'y': 520, 'r': 14, 'mu': 88200, 'color': '#2ec4a6', 'label': 'Scout', 'path': {'pts': [[150, 520], [810, 520]], 'speed': 110.0, 'phase': 0.0}},
        (480, 300, 16, 115200, '#7a6fd0', 'Hub'),
     ],
     "par": 3, "max_burns": 5,
     "cores": [(250, 328), (448, 357), (670, 356)]},
    {'name': 'Shards', 'intro': True, 'sub': 'New planet type: SHAPED planets are polygons, not circles. The gravity pulls from the middle - the corners bite.', 'start': (70, 300), 'target': (890, 300), 'planets': [{'x': 480, 'y': 300, 'r': 38, 'color': '#3a9ad9', 'label': 'Shard', 'shape': [[0, -38], [33, 19], [-33, 19]]}], 'barriers': [], 'par': 2, 'max_burns': 4, 'cores': [(247, 229), (462, 179), (684, 223)]},
    {'name': 'The Diamond', 'intro': True, 'sub': 'A diamond world, and a wormhole past it.', 'start': (70, 300), 'target': (890, 300), 'planets': [{'x': 480, 'y': 300, 'r': 38, 'color': '#2ec4a6', 'label': 'Diamond', 'shape': [[0, -36], [30, 0], [0, 36], [-30, 0]]}], 'wormholes': [(300, 150, 660, 450)], 'barriers': [], 'par': 2, 'max_burns': 4, 'cores': [(251, 234), (469, 189), (690, 240)]},
    {'name': 'Hex Field', 'intro': True, 'sub': 'A hexagon on the move. Time the launch - the corners sweep a wide arc.', 'start': (80, 300), 'target': (880, 300), 'planets': [{'x': 600, 'y': 300, 'r': 38, 'color': '#7a6fd0', 'label': 'Hex', 'shape': [[34, 0], [17, 29], [-17, 29], [-34, 0], [-17, -29], [17, -29]], 'orbit': {'cx': 480, 'cy': 300, 'radius': 120, 'speed': 0.25, 'phase': 0.0}}, {'x': 300, 'y': 450, 'r': 22, 'color': '#e08a3c', 'label': 'Low'}], 'fuel': [[533, 553]], 'barriers': [], 'par': 3, 'max_burns': 5, 'cores': [(260, 237), (464, 206), (673, 231)]},
    {'name': 'The Wedge', 'intro': True, 'sub': 'A triangle and a patrol. Pick your gap.', 'start': (70, 90), 'target': (890, 510), 'planets': [{'x': 480, 'y': 300, 'r': 38, 'color': '#c65b7a', 'label': 'Wedge', 'shape': [[0, -38], [33, 19], [-33, 19]]}, {'x': 250, 'y': 300, 'r': 20, 'color': '#3a9ad9', 'label': 'Sentry', 'path': {'pts': [[250, 300], [250, 500]], 'speed': 55.0, 'phase': 0.0}}], 'barriers': [], 'par': 3, 'max_burns': 5, 'cores': [(289, 108), (532, 171), (733, 324)]},
    {'name': 'Shard Storm', 'intro': True, 'sub': 'Two shaped worlds and a wormhole. Thread the storm.', 'start': (60, 520), 'target': (900, 80), 'planets': [{'x': 350, 'y': 380, 'r': 38, 'color': '#3a9ad9', 'label': 'Shard A', 'shape': [[0, -38], [33, 19], [-33, 19]]}, {'x': 640, 'y': 220, 'r': 38, 'color': '#e08a3c', 'label': 'Shard B', 'shape': [[0, -36], [34, -11], [21, 29], [-21, 29], [-34, -11]]}], 'wormholes': [(150, 120, 800, 480)], 'barriers': [], 'par': 3, 'max_burns': 5, 'cores': [(207, 343), (409, 192), (642, 98)]},
    {'name': 'Push Triangle', 'intro': True, 'sub': 'New: SHAPED REPULSORS push instead of pull. Thread the triangle gate.', 'start': (70, 300), 'target': (890, 300), 'planets': [{'x': 480, 'y': 120, 'r': 38, 'color': '#e08a3c', 'label': 'Post N', 'repel': True, 'shape': [[0, -38], [33, 19], [-33, 19]]}, {'x': 480, 'y': 480, 'r': 38, 'color': '#e08a3c', 'label': 'Post S', 'repel': True, 'shape': [[0, -38], [33, 19], [-33, 19]]}], 'barriers': [], 'par': 2, 'max_burns': 4, 'cores': [(264, 369), (469, 421), (674, 369)]},
    {'name': 'Diamond Push', 'intro': True, 'sub': 'A small diamond that pushes, a world that pulls. Ride both - dive under the diamond.', 'start': (70, 90), 'target': (890, 510), 'planets': [{'x': 480, 'y': 170, 'r': 38, 'color': '#d95f4b', 'label': 'Pusher', 'repel': True, 'shape': [[0, -24], [20, 0], [0, 24], [-20, 0]]}, {'x': 300, 'y': 430, 'r': 24, 'color': '#3a9ad9', 'label': 'Pull'}, {'x': 480, 'y': 300, 'r': 24, 'color': '#e08a3c', 'label': 'Block'}], 'barriers': [], 'par': 2, 'max_burns': 4, 'cores': [(292, 147), (511, 227), (687, 364)]},
    {'name': 'Pentagon Gate', 'intro': True, 'sub': 'The gate stands open - fly straight through, or take the wormhole for a shortcut.', 'start': (70, 300), 'target': (890, 300), 'planets': [], 'wormholes': [(200, 510, 760, 90)], 'fuel': [[611, 143]], 'barriers': [], 'par': 2, 'max_burns': 4, 'cores': [(125, 400), (171, 480), (815, 184)]},
    {'name': 'Repulsor Patrol', 'intro': True, 'sub': 'A small triangle repulsor on patrol. Cross between its passes.', 'start': (70, 120), 'target': (890, 480), 'planets': [{'x': 480, 'y': 120, 'r': 38, 'color': '#e08a3c', 'label': 'Sweeper', 'repel': True, 'shape': [[0, -24], [21, 12], [-21, 12]], 'path': {'pts': [[620, 120], [620, 480]], 'speed': 25.0, 'phase': 0.0}}, {'x': 480, 'y': 300, 'r': 20, 'color': '#2ec4a6', 'label': 'Anchor'}], 'barriers': [], 'par': 3, 'max_burns': 5, 'cores': [(297, 155), (524, 196), (697, 308)]},
    {'name': 'The Star', 'intro': True, 'sub': 'A star that pushes, two worlds that pull. The sharpest gate yet.', 'start': (60, 60), 'target': (900, 540), 'planets': [{'x': 480, 'y': 130, 'r': 38, 'color': '#d95f4b', 'label': 'Star', 'repel': True, 'shape': [[0.0, -28.0], [7.4, -10.2], [26.6, -8.7], [12.0, 3.9], [16.5, 22.7], [0.0, 12.6], [-16.5, 22.7], [-12.0, 3.9], [-26.6, -8.7], [-7.4, -10.2]]}, {'x': 480, 'y': 450, 'r': 22, 'color': '#3a9ad9', 'label': 'Low'}, {'x': 760, 'y': 480, 'r': 22, 'color': '#2ec4a6', 'label': 'High'}], 'barriers': [], 'par': 3, 'max_burns': 5, 'cores': [(222, 215), (375, 388), (614, 532)]},
    {"name": 'Moving Dock', "sub": 'New: the DOCK moves now - it circles its anchor. Launch when the ring is where your line ends.',
     "start": (70, 300), "target": {'x': 910, 'y': 300, 'orbit': {'cx': 840, 'cy': 300, 'radius': 70, 'speed': 0.2, 'phase': 0.0}},
     "planets": [
        {'x': 480, 'y': 300, 'r': 30, 'color': '#3a9ad9', 'label': 'Kepler'},
     ],
     "par": 2, "max_burns": 4,
     "cores": [(237, 456), (499, 531), (750, 442)]},
    {"name": 'Moving Pad', "sub": 'The PAD moves now - it circles while you aim. The launch point is wherever it is when you press SPACE.',
     "start": {'x': 140, 'y': 300, 'orbit': {'cx': 80, 'cy': 300, 'radius': 60, 'speed': 0.25, 'phase': 0.0}}, "target": (890, 300),
     "planets": [
        {'x': 480, 'y': 300, 'r': 30, 'color': '#3a9ad9', 'label': 'Kepler'},
     ],
     "fuel": [(409, 541)],
     "par": 2, "max_burns": 4,
     "cores": [(272, 490), (509, 547), (734, 467)]},
    {"name": 'Both Moving', "sub": 'The pad patrols, the dock circles. Two clocks, one line.',
     "start": {'x': 70, 'y': 500, 'path': {'pts': [[70, 500], [70, 100]], 'speed': 50.0, 'phase': 0.0}}, "target": {'x': 940, 'y': 300, 'orbit': {'cx': 880, 'cy': 300, 'radius': 60, 'speed': 0.2, 'phase': 0.0}},
     "planets": [
        {'x': 480, 'y': 300, 'r': 28, 'color': '#7a6fd0', 'label': 'Hub'},
     ],
     "par": 3, "max_burns": 5,
     "cores": [(252, 139), (446, 185), (634, 257)]},
    {"name": 'Patrol Dock', "sub": 'The dock runs a patrol line up and down. Dock when the ring is open.',
     "start": (70, 300), "target": {'x': 880, 'y': 100, 'path': {'pts': [[880, 100], [880, 500]], 'speed': 60.0, 'phase': 0.0}},
     "planets": [
        {'x': 480, 'y': 300, 'r': 26, 'color': '#3a9ad9', 'label': 'Mid'},
     ],
     "fuel": [(386, 411)],
     "par": 3, "max_burns": 5,
     "cores": [(264, 370), (467, 435), (674, 482)]},
    {"name": 'The Finale', "sub": 'Everything at once: a moving pad, a patrolling dock, a shaped world, and a repulsor. Fly it home.',
     "start": {'x': 160, 'y': 300, 'orbit': {'cx': 90, 'cy': 300, 'radius': 70, 'speed': 0.25, 'phase': 0.0}}, "target": {'x': 890, 'y': 120, 'path': {'pts': [[890, 120], [890, 480]], 'speed': 55.0, 'phase': 0.0}},
     "planets": [
        {'x': 400, 'y': 300, 'r': 38, 'color': '#3a9ad9', 'label': 'Shard', 'shape': [[0, -38], [33, 19], [-33, 19]]},
        {'x': 650, 'y': 300, 'r': 22, 'color': '#d95f4b', 'label': 'Bumper', 'repel': True},
     ],
     "fuel": [(447, 433)],
     "par": 3, "max_burns": 5,
     "cores": [(327, 404), (522, 445), (702, 468)]},
    {"name": 'Blink', "sub": "Blink's gravity winks on and off. Fly while it is dark.",
     "start": (70, 300), "target": (890, 300),
     "planets": [
        {'x': 480, 'y': 300, 'r': 30, 'color': '#3a9ad9', 'label': 'Blink', 'pulse': {'period': 4.0, 'on': 2.0, 'phase': 0.0}},
     ],
     "par": 2, "max_burns": 4,
     "cores": [(241, 384), (460, 446), (688, 384)]},
    {"name": 'Strobe Field', "sub": 'Two strobes, out of step. Thread the dark beats.',
     "start": (60, 90), "target": (900, 510),
     "planets": [
        {'x': 300, 'y': 200, 'r': 24, 'color': '#e08a3c', 'label': 'Strobe A', 'pulse': {'period': 3.0, 'on': 1.5, 'phase': 0.0}},
        {'x': 660, 'y': 400, 'r': 24, 'color': '#2ec4a6', 'label': 'Strobe B', 'pulse': {'period': 3.0, 'on': 1.5, 'phase': 1.5}},
     ],
     "par": 2, "max_burns": 4,
     "cores": [(201, 266), (401, 408), (624, 501)]},
    {'name': 'Pulse Gate', 'intro': True, 'sub': 'The gate posts push - but they blink. Thread the gap while it is dark.', 'start': (70, 300), 'target': (890, 300), 'planets': [{'x': 480, 'y': 120, 'r': 22, 'color': '#e08a3c', 'label': 'Post A', 'repel': True, 'pulse': {'period': 5.0, 'on': 2.5, 'phase': 0.0}}, {'x': 480, 'y': 480, 'r': 22, 'color': '#e08a3c', 'label': 'Post B', 'repel': True, 'pulse': {'period': 5.0, 'on': 2.5, 'phase': 0.0}}, {'x': 700, 'y': 150, 'r': 20, 'color': '#3a9ad9', 'label': 'Guide'}], 'barriers': [], 'par': 2, 'max_burns': 4, 'cores': [(251, 242), (428, 183), (619, 232)]},
    {"name": 'The Metronome', "sub": 'It swings and it blinks. Count the beat.',
     "start": (70, 90), "target": (890, 510),
     "planets": [
        {'x': 480, 'y': 300, 'r': 22, 'color': '#3a9ad9', 'label': 'Metronome', 'orbit': {'cx': 480, 'cy': 300, 'radius': 120, 'speed': 0.2, 'phase': -1.5708}, 'pulse': {'period': 6.0, 'on': 4.0, 'phase': 0.0}},
        {'x': 700, 'y': 450, 'r': 20, 'color': '#e08a3c', 'label': 'Anchor'},
     ],
     "par": 3, "max_burns": 5,
     "cores": [(175, 258), (314, 433), (556, 554)]},
    {"name": 'Blackout', "sub": 'A dark triangle, a wormhole, and a dock that will not sit still.',
     "start": (70, 300), "target": {'x': 880, 'y': 300, 'orbit': {'cx': 880, 'cy': 300, 'radius': 60, 'speed': 0.2, 'phase': 0.0}},
     "planets": [
        {'x': 480, 'y': 300, 'r': 34, 'color': '#c65b7a', 'label': 'Blackout', 'shape': [[0, -38], [33, 19], [-33, 19]], 'pulse': {'period': 4.0, 'on': 2.0, 'phase': 0.0}},
     ],
     "wormholes": [(150, 120, 800, 480)],
     "par": 3, "max_burns": 5,
     "cores": [(243, 163), (501, 91), (747, 178)]},
    {"name": 'One Two Three', "sub": 'The cores are numbered. Collect them in order.',
     "start": (70, 520), "target": (890, 80),
     "planets": [
        {'x': 350, 'y': 380, 'r': 30, 'color': '#3a9ad9', 'label': 'Bank A'},
        {'x': 640, 'y': 220, 'r': 30, 'color': '#e08a3c', 'label': 'Bank B'},
     ],
     "core_order": True,
     "par": 2, "max_burns": 4,
     "cores": [(316, 564), (583, 494), (798, 322)]},
    {'name': 'The Queue', 'intro': True, 'sub': 'Gate posts push. The cores wait in line.', 'start': (70, 300), 'target': (890, 300), 'planets': [{'x': 480, 'y': 120, 'r': 26, 'color': '#e08a3c', 'label': 'Post A', 'repel': True}, {'x': 480, 'y': 480, 'r': 26, 'color': '#e08a3c', 'label': 'Post B', 'repel': True}], 'barriers': [], 'core_order': True, 'par': 2, 'max_burns': 4, 'cores': [(259, 219), (468, 159), (675, 214)]},
    {"name": 'Follow the Leader', "sub": 'The leader swings around. Follow it, in order.',
     "start": (70, 90), "target": (890, 510),
     "planets": [
        {'x': 480, 'y': 300, 'r': 22, 'color': '#3a9ad9', 'label': 'Leader', 'orbit': {'cx': 480, 'cy': 300, 'radius': 120, 'speed': 0.2, 'phase': -1.5708}},
        {'x': 700, 'y': 450, 'r': 20, 'color': '#e08a3c', 'label': 'Anchor'},
     ],
     "core_order": True,
     "par": 3, "max_burns": 5,
     "cores": [(182, 273), (334, 465), (593, 562)]},
    {"name": 'Checkpoint Run', "sub": 'Through the wormhole, core by core, in order.',
     "start": (70, 90), "target": (890, 510),
     "planets": [
        {'x': 480, 'y': 300, 'r': 24, 'color': '#3a9ad9', 'label': 'Heart'},
        {'x': 700, 'y': 400, 'r': 20, 'color': '#e08a3c', 'label': 'Drift'},
     ],
     "wormholes": [(200, 510, 760, 90)],
     "core_order": True,
     "par": 3, "max_burns": 5,
     "cores": [(389, 68), (716, 97), (513, 556)]},
    {"name": 'Grand Tour', "sub": 'Everything you have learned, in order. Pad, blink, gate, dock.',
     "start": {'x': 90, 'y': 300, 'orbit': {'cx': 90, 'cy': 300, 'radius': 70, 'speed': 0.25, 'phase': 0.0}}, "target": {'x': 890, 'y': 300, 'path': {'pts': [[890, 120], [890, 480]], 'speed': 55.0, 'phase': 0.0}},
     "planets": [
        {'x': 400, 'y': 300, 'r': 28, 'color': '#3a9ad9', 'label': 'Blink', 'pulse': {'period': 4.0, 'on': 2.0, 'phase': 0.0}},
        {'x': 650, 'y': 300, 'r': 22, 'color': '#d95f4b', 'label': 'Bumper', 'repel': True},
     ],
     "fuel": [(522, 445)],
     "core_order": True,
     "par": 3, "max_burns": 5,
     "cores": [(335, 389), (526, 425), (711, 458)]},
]


# The campaign achievement counts the missions, so its text can never
# go stale when the campaign grows.
ACHIEVEMENTS = [(k, t, d.format(n=len(LEVELS)) if k == "campaign" else d)
                for k, t, d in ACHIEVEMENTS]


# ----------------------------------------------------------------------
# PHYSICS - pure functions, shared by the game and the trajectory preview
# ----------------------------------------------------------------------
def gravity_at(x, y, planets):
    """Total gravitational acceleration at (x, y), web-style softened."""
    ax = ay = 0.0
    for p in planets:
        px, py, mu = p[0], p[1], p[3]
        dx, dy = px - x, py - y
        d2 = dx * dx + dy * dy
        d = math.sqrt(d2) or 1.0
        a = mu / (d2 + GRAV_SOFT)
        ax += a * dx / d
        ay += a * dy / d
    return ax, ay


def step_physics(x, y, vx, vy, planets, dt):
    """One semi-implicit Euler step. Returns (x, y, vx, vy)."""
    ax, ay = gravity_at(x, y, planets)
    vx += ax * dt
    vy += ay * dt
    x += vx * dt
    y += vy * dt
    return x, y, vx, vy


def check_hit(x, y, planets, target, barriers=(), dock_pulses=None,
              barrier_pulses=None, t=0.0, dock_radii=None):
    """'crash' | 'dock' | 'lost' | None - same rules as the web edition.
    `target` is one (x, y) dock point, or a list of them: a level
    with several docks docks in ANY open one, so the preview must
    check them all, not just the first. `dock_pulses` / `barrier_pulses`
    are pulse specs parallel to `target` / `barriers` (None = always
    on): a dock whose pulse is OFF at t does not dock, and a barrier
    whose pulse is OFF at t does not crash. `dock_radii` is the
    per-dock radius parallel to `target` (None = the default 27).
    Defaults keep every existing caller all-on."""
    for p in planets:
        if planet_crashed(x, y, p):
            return "crash"
    if barriers:
        if barrier_pulses is None:
            active = list(barriers)
        else:
            active = [poly for i, poly in enumerate(barriers)
                      if pulse_on(barrier_pulses[i]
                                  if i < len(barrier_pulses) else None, t)]
        if active and point_in_barriers(x, y, active):
            return "crash"
    points = target if isinstance(target, list) else [target]
    for idx, (tx, ty) in enumerate(points):
        if dock_pulses is not None and not pulse_on(
                dock_pulses[idx] if idx < len(dock_pulses) else None, t):
            continue
        rad = DOCK_RADIUS
        if dock_radii is not None and idx < len(dock_radii):
            rad = dock_radii[idx]
        if (x - tx) ** 2 + (y - ty) ** 2 < rad ** 2:
            return "dock"
    if x < -LOST_MARGIN or x > WIDTH + LOST_MARGIN \
            or y < -LOST_MARGIN or y > HEIGHT + LOST_MARGIN:
        return "lost"
    return None


# ----------------------------------------------------------------------
# BARRIERS - solid polygonal walls a level can contain. The ship
# crashes if it flies into one. A barrier is just a list of points
# (a polygon); the editor builds them, and the barrier eraser cuts
# pieces out of them. The eraser works by clipping: a point is
# outside a convex clip polygon exactly when it is outside at least
# one of its edges, so subtracting a clip is the union of the
# subject clipped to the outside of each edge (Sutherland-Hodgman).
# That handles a corner bite, a full delete, and a hole punched in
# the middle (the "donut") with one algorithm, and the pieces may
# overlap - they are drawn and collided as a union, so overlaps are
# harmless. A concave eraser shape is triangulated first (triangles
# are convex), so it works too.
# ----------------------------------------------------------------------
BARRIER_FILL = "#6b2f2c"
BARRIER_MAX = 36          # polygons per level
BARRIER_MAX_PTS = 64      # points per polygon
BARRIER_MIN_AREA = 25.0   # px^2 - anything smaller is a sliver, drop it


def polygon_area(pts):
    """Signed area (shoelace); positive = counter-clockwise."""
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return a / 2.0


def clean_poly(pts):
    """Drop consecutive duplicate points (and a closing repeat of
    the first point)."""
    out = []
    for q in pts:
        if not out or (q[0] != out[-1][0] or q[1] != out[-1][1]):
            out.append([q[0], q[1]])
    if len(out) > 1 and out[0] == out[-1]:
        out.pop()
    return out


def point_in_polygon(x, y, pts):
    """Even-odd ray cast."""
    inside = False
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xin = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xin:
                inside = not inside
    return inside


def point_in_barriers(x, y, barriers):
    return any(point_in_polygon(x, y, pts) for pts in barriers)


def _ed_planet_covers(p, gx, gy):
    """True when the point sits inside this planet's crash radius
    (radius + CRASH_PAD; shaped planets test against the polygon
    itself) - the spot a pad or dock refuses."""
    if p.get("shape"):
        pts = shape_abs_points(p["x"], p["y"], p["shape"])
        return point_in_polygon(gx, gy, pts) or \
            dist_to_poly(gx, gy, pts) < CRASH_PAD
    return math.hypot(gx - p["x"], gy - p["y"]) < p["r"] + CRASH_PAD


def _ed_on_planet(ed, gx, gy):
    """True when the point sits inside a planet's crash radius
    (radius + CRASH_PAD, the same rule check_hit uses): the pad
    and the dock both refuse such a spot, or the ship would crash
    the instant it launched / could never dock there. Shaped
    planets test against the polygon itself."""
    return any(_ed_planet_covers(p, gx, gy) for p in ed["planets"])


def _clip_halfplane(pts, ax, ay, bx, by):
    """Sutherland-Hodgman: keep the part of polygon `pts` on the
    RIGHT of the directed edge a -> b (the outside of a
    counter-clockwise clip polygon)."""
    if not pts:
        return []

    def cross(px, py):
        return (bx - ax) * (py - ay) - (by - ay) * (px - ax)

    out = []
    n = len(pts)
    for i in range(n):
        cx, cy = pts[i]
        px, py = pts[i - 1]
        cc = cross(cx, cy)
        pc = cross(px, py)
        if cc <= 0.0:
            if pc > 0.0:
                t = pc / (pc - cc)
                out.append([px + (cx - px) * t, py + (cy - py) * t])
            out.append([cx, cy])
        elif pc <= 0.0:
            t = pc / (pc - cc)
            out.append([px + (cx - px) * t, py + (cy - py) * t])
    return clean_poly(out)


def _round_poly(pts):
    return [[round(q[0], 1), round(q[1], 1)] for q in pts]


def _polys_intersect(a, b):
    """True if polygons a and b overlap (an edge crossing, or a
    vertex of one inside the other - which also covers one polygon
    sitting entirely inside the other)."""
    for i in range(len(a)):
        for j in range(len(b)):
            if _segments_cross(a[i], a[(i + 1) % len(a)],
                               b[j], b[(j + 1) % len(b)]):
                return True
    if point_in_polygon(a[0][0], a[0][1], b) or \
            point_in_polygon(b[0][0], b[0][1], a):
        return True
    return False


def subtract_polygon(subject, clip):
    """subject minus clip (both polygons), as a list of polygons.
    The clip must be convex; a concave clip is triangulated first
    by the caller. Pieces may overlap - they are a union."""
    sub = clean_poly(subject)
    clp = clean_poly(clip)
    if len(sub) < 3 or len(clp) < 3:
        return [sub] if len(sub) >= 3 else []
    if abs(polygon_area(sub)) < BARRIER_MIN_AREA:
        return []
    if abs(polygon_area(clp)) < BARRIER_MIN_AREA:
        return [sub]
    if polygon_area(clp) < 0:
        clp = list(reversed(clp))   # interior on the left of each edge
    if not _polys_intersect(sub, clp):
        return [sub]   # nowhere near the clip: leave it alone
    pieces = []
    seen = set()
    for i in range(len(clp)):
        ax, ay = clp[i]
        bx, by = clp[(i + 1) % len(clp)]
        piece = _clip_halfplane(sub, ax, ay, bx, by)
        if len(piece) >= 3 and abs(polygon_area(piece)) >= BARRIER_MIN_AREA:
            piece = _round_poly(piece)
            key = tuple((q[0], q[1]) for q in piece)
            if key not in seen:
                seen.add(key)
                pieces.append(piece)
    return pieces


def subtract_rect(poly, x0, y0, x1, y1):
    """poly minus an axis-aligned rectangle (x0, y0, x1, y1)."""
    return subtract_polygon(poly, [[x0, y0], [x1, y0], [x1, y1], [x0, y1]])


def triangulate(pts):
    """Ear clipping: a (possibly concave) polygon as a list of
    triangles. Returns [] if the polygon is degenerate."""
    poly = clean_poly(pts)
    if len(poly) < 3 or abs(polygon_area(poly)) < BARRIER_MIN_AREA:
        return []
    if polygon_area(poly) < 0:
        poly = list(reversed(poly))
    work = [list(q) for q in poly]
    tris = []
    guard = 0
    while len(work) > 3 and guard < 100:
        guard += 1
        n = len(work)
        cut = False
        for i in range(n):
            a, b, c = work[i - 1], work[i], work[(i + 1) % n]
            # convex corner? (left turn for a CCW polygon)
            if (b[0] - a[0]) * (c[1] - b[1]) - \
                    (b[1] - a[1]) * (c[0] - b[0]) <= 0:
                continue
            ear = True
            for q in work:
                if q is a or q is b or q is c:
                    continue
                if point_in_polygon(q[0], q[1], [a, b, c]):
                    ear = False
                    break
            if ear:
                tris.append([a, b, c])
                del work[i]
                cut = True
                break
        if not cut:
            break   # degenerate (self-intersecting?) - give up
    if len(work) == 3:
        tris.append(work)
    return tris


def _segments_cross(p1, p2, p3, p4):
    """True if segments p1-p2 and p3-p4 properly cross (not just
    touching at a shared endpoint)."""
    def cross(ax, ay, bx, by):
        return ax * by - ay * bx
    d1 = cross(p2[0] - p1[0], p2[1] - p1[1], p3[0] - p1[0], p3[1] - p1[1])
    d2 = cross(p2[0] - p1[0], p2[1] - p1[1], p4[0] - p1[0], p4[1] - p1[1])
    d3 = cross(p4[0] - p3[0], p4[1] - p3[1], p1[0] - p3[0], p1[1] - p3[1])
    d4 = cross(p4[0] - p3[0], p4[1] - p3[1], p2[0] - p3[0], p2[1] - p3[1])
    return ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)) \
        and d1 != 0 and d2 != 0 and d3 != 0 and d4 != 0


def _polys_intersect(a, b):
    """True if polygons a and b overlap at all: a point of either
    inside the other, or any two edges properly crossing. Used by
    subtract_polygon to skip a clip that is nowhere near the
    subject - a clip that only grazes a wall still cuts it, so
    there is never a sliver left behind."""
    for (qx, qy) in a:
        if point_in_polygon(qx, qy, b):
            return True
    for (qx, qy) in b:
        if point_in_polygon(qx, qy, a):
            return True
    for i in range(len(a)):
        for j in range(len(b)):
            if _segments_cross(a[i], a[(i + 1) % len(a)],
                               b[j], b[(j + 1) % len(b)]):
                return True
    return False


def polygon_is_simple(pts):
    """True if no two non-adjacent edges of the polygon cross
    (a bowtie is not a real shape)."""
    n = len(pts)
    for i in range(n):
        for j in range(i + 1, n):
            if i == j or (i + 1) % n == j or (j + 1) % n == i:
                continue
            if _segments_cross(pts[i], pts[(i + 1) % n],
                               pts[j], pts[(j + 1) % n]):
                return False
    return True


def erase_from_barriers(barriers, clip):
    """Subtract `clip` (a rectangle [x0, y0, x1, y1] or a polygon
    list of points) from every barrier polygon. Returns the new
    list of polygons. A moving barrier's pieces keep its motion
    and pulse - the wall was cut, not stopped, so the pieces
    still ride the same orbit or path and blink on the same
    cycle."""
    if isinstance(clip, tuple) and len(clip) == 4 and \
            all(isinstance(v, (int, float)) for v in clip):
        clips = [[clip[0], clip[1]], [clip[2], clip[1]],
                 [clip[2], clip[3]], [clip[0], clip[3]]]
        clips = [clips]
    else:
        clp = clean_poly(clip)
        if len(clp) < 3 or abs(polygon_area(clp)) < BARRIER_MIN_AREA:
            return barriers
        if _polygon_is_convex(clp):
            clips = [clp]
        else:
            clips = triangulate(clp) or [clp]
    out = []
    for entry in barriers:
        if isinstance(entry, dict):
            pieces = [entry["poly"]]
            for clp in clips:
                nxt = []
                for piece in pieces:
                    nxt.extend(subtract_polygon(piece, clp))
                pieces = nxt
                if not pieces:
                    break
            motion = {k: entry[k] for k in ("orbit", "path", "pulse")
                      if k in entry}
            if entry.get("label"):
                # a cut wall keeps its name on every piece, the
                # same way the pieces keep its motion
                motion["label"] = str(entry["label"])[:18]
            for piece in pieces:
                # each piece gets its OWN copy of the motion /
                # pulse dicts: sharing them would make an orbit
                # speed edit (or a drag shifting the orbit centre)
                # on one piece silently change every other piece
                out.append({"poly": piece, **copy.deepcopy(motion)}
                           if motion else piece)
            continue
        pieces = [entry]
        for clp in clips:
            nxt = []
            for piece in pieces:
                nxt.extend(subtract_polygon(piece, clp))
            pieces = nxt
            if not pieces:
                break
        out.extend(pieces)
    return out[:BARRIER_MAX * 4]


def _polygon_is_convex(pts):
    """True if every turn of the polygon goes the same way."""
    n = len(pts)
    sign = 0
    for i in range(n):
        ax, ay = pts[i - 1]
        bx, by = pts[i]
        cx, cy = pts[(i + 1) % n]
        cr = (bx - ax) * (cy - by) - (by - ay) * (cx - bx)
        if cr != 0:
            s = 1 if cr > 0 else -1
            if sign == 0:
                sign = s
            elif sign != s:
                return False
    return True


def level_barriers(lv):
    """Normalize a level dict's barriers. A plain polygon stays a
    list of points; a dict entry {"poly": [...], "orbit"/"path": ...}
    is a moving barrier, normalized the same way with its motion
    validated (a bad motion is dropped and the wall stays static).
    A barrier covering the pad or the dock is dropped - the level
    would be unplayable."""
    out = []
    start = lv.get("start")
    target = lv.get("target")
    start_xy = mover_xy(start) if start is not None else None
    target_xy = mover_xy(target) if target is not None else None
    for b in lv.get("barriers", [])[:BARRIER_MAX]:
        if isinstance(b, dict):
            raw = b.get("poly")
            if not isinstance(raw, (list, tuple)):
                continue
        elif isinstance(b, (list, tuple)):
            raw = b
        else:
            continue
        pts = [[max(0.0, min(WIDTH, float(q[0]))),
                max(0.0, min(HEIGHT, float(q[1])))]
               for q in raw[:BARRIER_MAX_PTS]
               if isinstance(q, (list, tuple)) and len(q) == 2]
        pts = clean_poly(pts)
        if len(pts) < 3 or abs(polygon_area(pts)) < BARRIER_MIN_AREA:
            continue
        if start_xy is not None and point_in_polygon(start_xy[0],
                                                     start_xy[1], pts):
            continue
        if target_xy is not None and point_in_polygon(target_xy[0],
                                                      target_xy[1], pts):
            continue
        if isinstance(b, dict):
            entry = {"poly": pts}
            label = str(b.get("label", ""))[:18]
            if label:
                entry["label"] = label
            pulse = _norm_pulse(b.get("pulse"))
            if pulse is not None:
                entry["pulse"] = pulse
            try:
                orb = _code_orbit(b.get("orbit"))
            except ValueError:
                orb = None
            if orb is not None:
                entry["orbit"] = orb
            try:
                pth = _code_path(b.get("path"))
            except ValueError:
                pth = None
            if pth is not None:
                entry["path"] = pth
            if "path" in entry:
                entry.pop("orbit", None)   # one motion type, path wins
            out.append(entry if "orbit" in entry or "path" in entry
                       or "pulse" in entry or "label" in entry else pts)
        else:
            out.append(pts)
    return out


def _pickup_rotation(entry):
    """A pickup icon's saved rotation, in degrees clockwise on screen."""
    if not isinstance(entry, dict):
        return 0.0
    try:
        angle = float(entry.get("rotation", 0.0))
    except (TypeError, ValueError):
        return 0.0
    if not math.isfinite(angle):
        return 0.0
    angle = round(angle % 360.0, 2)
    return 0.0 if angle >= 360.0 else angle


def _core_numbered(entry):
    """True when a core entry is one of the level's numbered cores:
    a dict carrying "numbered" as True (legacy) or as an int 1..24.
    A plain [x, y] list is never numbered, and fuel entries never
    are."""
    if not isinstance(entry, dict):
        return False
    n = entry.get("numbered")
    if n is True:
        return True
    return isinstance(n, int) and not isinstance(n, bool) \
        and 1 <= n <= 24


def _ordered_core_numbers(entries, core_order):
    """Display numbers for a level's cores: {index: number} for the
    cores that must be collected in order. The dict is sorted by
    number ascending, so its iteration order IS the collection
    order (flight, _dense_flight and simulate all take the first
    uncollected entry as the due core). Every core when the level
    sets core_order (1..N in list order); otherwise only the cores
    carrying "numbered". A stored int is that core's number; a
    legacy boolean True takes the next free number in list order;
    a duplicate int is reassigned to the next free number (the
    later core in list order loses). Anything else on "numbered"
    (0, negative, >24, a float, a string) is ignored - the core
    just collects free."""
    if core_order:
        return {i: i + 1 for i in range(len(entries))}
    numbered = []
    for i, e in enumerate(entries):
        if not isinstance(e, dict):
            continue
        n = e.get("numbered")
        if n is True:
            numbered.append((i, None))
        elif isinstance(n, int) and not isinstance(n, bool) \
                and 1 <= n <= 24:
            numbered.append((i, n))
    resolved = {}
    used = set()
    for i, n in numbered:
        if n is not None and n not in used:
            resolved[i] = n
            used.add(n)
    nxt = 1
    for i, n in numbered:
        if i in resolved:
            continue
        while nxt in used:
            nxt += 1
        resolved[i] = nxt
        used.add(nxt)
    return dict(sorted(resolved.items(), key=lambda kv: kv[1]))


def _normalize_pickup(entry):
    """A core/fuel mover with its icon rotation preserved, plus a
    core's "numbered" value when set (an int 1..24, or legacy
    True)."""
    mv = normalize_mover(entry)
    angle = _pickup_rotation(entry)
    if angle:
        mv["rotation"] = angle
    if _core_numbered(entry):
        mv["numbered"] = entry["numbered"]
    return mv


def _pickup_copy(entry):
    """A core/fuel entry deep-copied for the editor."""
    if isinstance(entry, dict):
        return _normalize_pickup(entry)
    return [entry[0], entry[1]]


def _pickup_out(entry, default=CORE_RADIUS):
    """A core/fuel entry for a saved level: a plain (x, y) tuple
    when static, a dict with its orbit/path when it moves. A
    resized pickup also becomes a dict carrying "r" (omitted when
    it equals the default, to keep the data clean), and a numbered
    core becomes a dict carrying "numbered": its stored number
    (or legacy True)."""
    mv = _normalize_pickup(entry)
    r = mv.get("r")
    if r is not None and r == default:
        r = None
    rotation = mv.get("rotation", 0.0)
    numbered = _core_numbered(mv)
    if mv.get("orbit") or mv.get("path") or mv.get("pulse") \
            or r is not None or rotation or numbered:
        out = {"x": mv["x"], "y": mv["y"]}
        if mv.get("orbit"):
            out["orbit"] = mv["orbit"]
        if mv.get("path"):
            out["path"] = mv["path"]
        if mv.get("pulse"):
            out["pulse"] = dict(mv["pulse"])
        if r is not None:
            out["r"] = r
        if rotation:
            out["rotation"] = rotation
        if numbered:
            out["numbered"] = mv["numbered"]
        return out
    return (mv["x"], mv["y"])


def _pickup_pos(entry, t):
    """A core/fuel entry's position at time t."""
    return mover_at(normalize_mover(entry), t)


def _clamp_r(value, lo, hi, default):
    """A radius clamped into its bounds; a missing or bad value
    reads as the default."""
    try:
        r = float(value)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(r):
        return default
    return max(float(lo), min(float(hi), r))


def _valid_r(value, lo, hi, what):
    """An "r" from a share code: a number inside its bounds, or
    ValueError (a bad code is rejected, not silently fixed)."""
    try:
        r = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{what} is not a number")
    if not math.isfinite(r) or r < lo or r > hi:
        raise ValueError(f"{what} is out of range")
    return r


def _parse_hundredths(text, allow_negative=False):
    """A typed decimal with at most two places (hundredths), or None
    when the text is not one - bad text, inf/nan, or more than two
    decimals are rejected, not rounded. allow_negative permits a
    leading minus (the angle box, -180..180)."""
    s = str(text).strip()
    if not s:
        return None
    neg = False
    if allow_negative and s.startswith("-"):
        neg = True
        s = s[1:]
        if not s:
            return None
    parts = s.split(".")
    if len(parts) > 2:
        return None
    whole, frac = parts[0], (parts[1] if len(parts) == 2 else "")
    if not whole.isdigit() or (frac and not frac.isdigit()):
        return None
    if len(frac) > 2:
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    if not math.isfinite(v):
        return None
    if v == 0.0:
        return 0.0     # "-0" is zero, not negative zero: the box
                       # must show 0.00, never -0.00
    return -v if neg else v


def _parse_scale_text(text):
    """A typed scale value: a plain number with at most two
    decimal places (hundredths, like 2.12), or None when the
    text is not one - bad text, inf/nan, or more than two
    decimals are rejected, not rounded."""
    return _parse_hundredths(text)


def _valid_scale(value, default=1.0):
    """A scale clamped into 1.00..2.00 and rounded to hundredths;
    a missing or bad value reads as the default."""
    try:
        v = float(value)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(v):
        return default
    return round(max(SCALE_MIN, min(SCALE_MAX, v)), 2)


def _setting_bool(value):
    """A boolean setting read from the save: the game writes real
    booleans, so those (and a missing key's default) pass through
    unchanged. A hand-edited string reads by its words - "false"
    is False, not bool("false") - and anything else keeps plain
    truthiness (0 / None / [] are False, 1 / [1] are True)."""
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in ("true", "1", "yes", "on")
    return bool(value)


def _guard_list(raw):
    """A save field that must be a list: anything else reads as []."""
    return raw if isinstance(raw, list) else []


def _record_ints(raw, lo=None, hi=None):
    """A record map (stars/cores/flybys) read from a save: keep only
    entries whose value parses as an int, clamped into [lo, hi].
    A wrong-typed field reads as an empty map instead of wiping
    the whole save (dict("junk") used to kill the load)."""
    if not isinstance(raw, dict):
        return {}
    out = {}
    for k, v in raw.items():
        if isinstance(v, bool):
            continue
        try:
            iv = int(v)
        except (TypeError, ValueError, OverflowError):
            continue
        if lo is not None and iv < lo:
            iv = lo
        if hi is not None and iv > hi:
            iv = hi
        out[k] = iv
    return out


def _mover_ok(value):
    """True when a start/target/pickup entry normalizes to a finite
    t=0 position - the probe a saved custom level must pass."""
    try:
        x, y = mover_at(normalize_mover(value), 0.0)
    except Exception:
        return False
    return math.isfinite(x) and math.isfinite(y)


def _sanitize_custom_level(lv):
    """A saved custom level made safe to open, or None when it is
    not a level at all. A hand-edited save could carry a custom
    missing name/sub/par/max_burns, or with junk planet entries:
    the old shallow filter (start/target/planets/cores present)
    let those through and load_level crashed on them. Missing or
    wrong-typed fields drop to defaults and junk entries are
    filtered out; a well-formed level (anything the editor or an
    import produced) comes through with its values unchanged, so
    records keyed by custom index keep pointing at the same level.
    """
    if not isinstance(lv, dict):
        return None
    out = dict(lv)
    name = out.get("name")
    out["name"] = name[:LEVEL_NAME_MAX] if isinstance(name, str) \
        and name.strip() else "Custom level"
    if not isinstance(out.get("sub"), str):
        out["sub"] = ""

    def _int_in(value, lo, hi, default):
        try:
            return max(lo, min(hi, int(value)))
        except (TypeError, ValueError, OverflowError):
            return default

    out["par"] = _int_in(out.get("par"), 1, 20, 1)
    out["max_burns"] = max(out["par"],
                           _int_in(out.get("max_burns"), 2, 20,
                                   max(3, out["par"])))
    for key, plural, cap, default in (
            ("start", "starts", STARTS_MAX, (80, 300)),
            ("target", "targets", DOCKS_MAX, (880, 300))):
        raw = out.get(plural)
        if isinstance(raw, list) and raw:
            good = [m for m in raw if _mover_ok(m)][:cap]
            if good:
                out[plural] = good
                if not _mover_ok(out.get(key)):
                    out[key] = good[0]
            else:
                del out[plural]
        elif plural in out:
            del out[plural]
        if not _mover_ok(out.get(key)):
            out[key] = list(default)

    def _planet_ok(entry):
        try:
            sp = level_specs({"planets": [entry]})[0]
        except Exception:
            return False
        return all(math.isfinite(sp[k]) for k in ("x", "y", "r")) \
            and isinstance(sp["color"], str) \
            and isinstance(sp["label"], str)

    planets = out.get("planets")
    out["planets"] = [q for q in planets if _planet_ok(q)] \
        if isinstance(planets, list) else []
    for key in ("cores", "fuel"):
        raw = out.get(key)
        if isinstance(raw, list):
            out[key] = [c for c in raw if _mover_ok(c)]
        elif key in out:
            del out[key]
    if "cores" not in out:
        out["cores"] = []
    raw = out.get("wormholes")
    if isinstance(raw, list):
        out["wormholes"] = [w for w in raw
                            if _norm_wormhole(w) is not None]
    elif "wormholes" in out:
        del out["wormholes"]
    raw = out.get("barriers")
    if isinstance(raw, list):
        kept = []
        for b in raw:
            try:
                level_barriers({"barriers": [b],
                                "start": out["start"],
                                "target": out["target"]})
            except Exception:
                continue
            kept.append(b)
        out["barriers"] = kept
    elif "barriers" in out:
        del out["barriers"]
    tl = out.get("time_limit")
    if "time_limit" in out and not (isinstance(tl, (int, float))
                                    and math.isfinite(tl)):
        del out["time_limit"]
    for key in ("probes", "probe_par"):
        if key in out:
            try:
                out[key] = int(out[key])
            except (TypeError, ValueError, OverflowError):
                del out[key]
    if "core_order" in out:
        out["core_order"] = bool(out["core_order"])
    return out


def core_r(entry, default=CORE_RADIUS):
    """A core's collection radius: its "r" when set, else 19."""
    if isinstance(entry, dict) and "r" in entry:
        return _clamp_r(entry["r"], CORE_R_MIN, CORE_R_MAX, default)
    return default


def fuel_r(entry, default=FUEL_RADIUS):
    """A fuel canister's collection radius: its "r" when set, else 19."""
    if isinstance(entry, dict) and "r" in entry:
        return _clamp_r(entry["r"], FUEL_R_MIN, FUEL_R_MAX, default)
    return default


def pad_r(spec, default=PAD_RADIUS):
    """A start pad's radius: its "r" when set, else 12."""
    if isinstance(spec, dict) and "r" in spec:
        return _clamp_r(spec["r"], PAD_R_MIN, PAD_R_MAX, default)
    return default


def dock_r(spec, default=DOCK_RADIUS):
    """A dock's radius: its "r" when set, else 27."""
    if isinstance(spec, dict) and "r" in spec:
        return _clamp_r(spec["r"], DOCK_R_MIN, DOCK_R_MAX, default)
    return default


def wormhole_r(entry, default=WORMHOLE_RADIUS):
    """A wormhole pair's warp radius: its "r" when set, else 17.
    Both mouths share the pair's size."""
    if isinstance(entry, dict) and "r" in entry:
        return _clamp_r(entry["r"], WORMHOLE_R_MIN, WORMHOLE_R_MAX,
                        default)
    return default


def planet_true_r(pl):
    """A planet's true radius: for a shaped planet the bounding
    radius of its shape (the stored "r" can be stale - a shape
    drawn big keeps a small "r" while its corners reach further);
    for a round planet the stored "r"."""
    shape = pl.get("shape") if isinstance(pl, dict) else None
    if shape:
        return max(math.hypot(dx, dy) for dx, dy in shape)
    return pl["r"]


def planet_mass(pl, default=MASS_DEFAULT):
    """A planet's gravity multiplier: its "mass" when set, else
    1.0. It scales the pull (or the push, for a repulsor) only -
    the planet's size and crash zone are untouched."""
    if isinstance(pl, dict) and "mass" in pl:
        return _clamp_r(pl["mass"], MASS_MIN, MASS_MAX, default)
    return default


def _barrier_poly(entry):
    """The stored (t=0) polygon of a barrier entry, plain or moving."""
    if isinstance(entry, dict):
        return entry["poly"]
    return entry


def _barrier_moves(entry):
    """True when a barrier entry rides an orbit or a path."""
    return isinstance(entry, dict) and bool(entry.get("orbit")
                                           or entry.get("path"))


def barrier_centroid(poly):
    """The center of a barrier polygon (the point its orbit/path
    is measured from)."""
    return (sum(q[0] for q in poly) / len(poly),
            sum(q[1] for q in poly) / len(poly))


def rotate_poly(pts, cx, cy, deg):
    """Polygon points rotated around (cx, cy) by deg degrees
    (positive = clockwise on screen, y down). Rounded to 2
    decimals so the level data stays clean."""
    th = math.radians(deg)
    c, s = math.cos(th), math.sin(th)
    return [[round(cx + (qx - cx) * c - (qy - cy) * s, 2),
             round(cy + (qx - cx) * s + (qy - cy) * c, 2)]
            for (qx, qy) in pts]


def barrier_poly_at(entry, t):
    """A barrier's polygon at mission time t: static barriers are
    unchanged; moving ones translate so the whole wall rides its
    orbit/path (the mover's position is the wall's offset from
    where it started, so a cut-up wall keeps moving as one piece)."""
    if not _barrier_moves(entry):
        return _barrier_poly(entry)
    poly = entry["poly"]
    x0, y0 = mover_at(entry, 0.0)
    x, y = mover_at(entry, t)
    dx, dy = x - x0, y - y0
    return [[q[0] + dx, q[1] + dy] for q in poly]


def barriers_at(barriers, t):
    """Every barrier polygon at mission time t."""
    return [barrier_poly_at(b, t) for b in barriers]


def _barrier_copy(entry):
    """A deep copy of a barrier entry (plain polygon or moving dict)."""
    if not isinstance(entry, dict):
        return [list(q) for q in entry]
    out = {"poly": [list(q) for q in entry["poly"]]}
    if entry.get("label"):
        out["label"] = str(entry["label"])[:18]
    if entry.get("pulse"):
        out["pulse"] = dict(entry["pulse"])
    if entry.get("orbit"):
        out["orbit"] = dict(entry["orbit"])
    if entry.get("path"):
        out["path"] = {"pts": [list(q) for q in entry["path"]["pts"]],
                       "speed": entry["path"].get("speed", 60.0),
                       "phase": entry["path"].get("phase", 0.0),
                       "loop": entry["path"].get("loop") is True}
    return out


def _barrier_to_code(entry):
    """A barrier for a share code: a plain polygon list, or a dict
    with its label and its orbit/path when it moves."""
    if isinstance(entry, dict):
        out = {"poly": [[q[0], q[1]] for q in entry["poly"]]}
        if entry.get("label"):
            out["label"] = str(entry["label"])[:18]
        if entry.get("pulse"):
            out["pulse"] = dict(entry["pulse"])
        if entry.get("orbit"):
            out["orbit"] = entry["orbit"]
        if entry.get("path"):
            out["path"] = entry["path"]
        return out
    return [[q[0], q[1]] for q in entry]


def path_position(pts, speed, phase, t, loop=False):
    """Position along a polyline path at time t. Normally the planet
    ping-pongs along the points at `speed` px/s; `phase` (0..1) is
    where it starts in the cycle. With `loop` the route closes (the
    last point connects back to the first) and the planet rides it
    in a circle, like an orbit. Pure function of t, like orbits."""
    if len(pts) < 2:
        return float(pts[0][0]), float(pts[0][1])
    route = list(pts) + [pts[0]] if loop else list(pts)
    segs = []
    total = 0.0
    for i in range(len(route) - 1):
        d = math.hypot(route[i + 1][0] - route[i][0],
                       route[i + 1][1] - route[i][1])
        segs.append(d)
        total += d
    if total <= 0:
        return float(pts[0][0]), float(pts[0][1])
    if loop:
        s = (phase * total + speed * t) % total
    else:
        cycle = 2.0 * total
        s = (phase * cycle + speed * t) % cycle
        if s > total:
            s = cycle - s
    for i, d in enumerate(segs):
        if s <= d or i == len(segs) - 1:
            f = 0.0 if d == 0 else s / d
            return (route[i][0] + (route[i + 1][0] - route[i][0]) * f,
                    route[i][1] + (route[i + 1][1] - route[i][1]) * f)
        s -= d
    return float(pts[-1][0]), float(pts[-1][1])


# ----------------------------------------------------------------------
# MOVING START / DOCK - the pad and the station can ride an orbit or
# a patrol path, just like a planet. A mover spec is a dict with
# "x", "y" plus an optional "orbit" or "path" (the same shapes a
# planet uses); a plain (x, y) tuple is a static mover. They run on
# the mission clock, so the pad is somewhere else every second and
# the launch point moves with it.
# ----------------------------------------------------------------------
def normalize_mover(value):
    """A start/target as a mover dict. A plain (x, y) tuple becomes
    a static mover. An optional "r" radius is kept (clamped to the
    widest resizable range); the kind-specific readers clamp it
    further to their own bounds."""
    if isinstance(value, dict):
        mv = {"x": float(value.get("x", 0.0)),
              "y": float(value.get("y", 0.0))}
        if value.get("orbit"):
            mv["orbit"] = dict(value["orbit"])
        if value.get("path"):
            mv["path"] = {"pts": [list(q) for q in value["path"]["pts"]],
                          "speed": value["path"].get("speed", 60.0),
                          "phase": value["path"].get("phase", 0.0),
                          "loop": value["path"].get("loop") is True}
        pulse = _norm_pulse(value.get("pulse"))
        if pulse is not None:
            mv["pulse"] = pulse
        if value.get("r") is not None:
            try:
                r = float(value["r"])
            except (TypeError, ValueError):
                r = None
            if r is not None and math.isfinite(r):
                mv["r"] = max(5.0, min(100.0, r))
        return mv
    return {"x": float(value[0]), "y": float(value[1])}


def mover_at(spec, t):
    """Position of a start/target mover at mission time t. A static
    mover never moves; an orbit/path mover rides its route on the
    same clock as the planets."""
    if isinstance(spec, dict):
        if spec.get("path"):
            return path_position(spec["path"]["pts"],
                                 spec["path"].get("speed", 60.0),
                                 spec["path"].get("phase", 0.0), t,
                                 loop=bool(spec["path"].get("loop")))
        if spec.get("orbit"):
            orb = spec["orbit"]
            ang = orb["phase"] + orb["speed"] * t
            return (orb["cx"] + math.cos(ang) * orb["radius"],
                    orb["cy"] + math.sin(ang) * orb["radius"])
        return (spec["x"], spec["y"])
    return (float(spec[0]), float(spec[1]))


def mover_xy(spec):
    """Static (t=0) position of a mover spec."""
    return mover_at(spec, 0.0)


def _clamp_orbit_speed(v, direction=0):
    """An orbit speed in the editor's range: -1.5..1.5 rad/s, and
    never a dead stop - a speed too close to zero snaps to 0.05,
    the same rule the wheel uses (a frozen orbit is a static
    planet, which the Planet tool already makes). A step that
    crosses zero (the spinbox arrows, like the wheel) snaps to
    the far side instead: stepping down through zero lands on
    -0.05, stepping up on +0.05. A typed value has no direction
    and keeps the plain +0.05 snap."""
    v = max(-1.5, min(1.5, float(v)))
    if abs(v) < 0.025:
        v = -0.05 if direction < 0 else 0.05
    return round(v, 2)


def _clamp_path_speed(v):
    """A path speed in the editor's range: 5..300 px/s."""
    return round(max(5.0, min(300.0, float(v))), 1)


def _ed_motion_parts(spec):
    """Label parts for one moving/pulsing editor object (a mover
    dict, a core/fuel dict, or a wormhole mouth): its orbit
    readout, path readout and pulse readout, in the planet style
    ("orbit 120 speed +0.25", "path 3pts speed 60", "PULSE 4/2s").
    A plain [x, y] entry has no parts."""
    if not isinstance(spec, dict):
        return []
    parts = []
    if spec.get("orbit"):
        parts.append(f'orbit {spec["orbit"]["radius"]:.0f}'
                     f' speed {spec["orbit"]["speed"]:+.2f}')
    if spec.get("path"):
        seg = (f'path {len(spec["path"]["pts"])}pts'
               f' speed {spec["path"]["speed"]:.0f}')
        if spec["path"].get("loop"):
            seg += " LOOP"
        parts.append(seg)
    if spec.get("pulse"):
        parts.append(f'PULSE {spec["pulse"]["period"]:g}/'
                     f'{spec["pulse"]["on"]:g}s')
    return parts


def _mover_out(mv, default=None):
    """An editor mover as a level start/target: a plain (x, y) tuple
    when static, a dict with its orbit/path when it moves. A
    resized pad/dock also becomes a dict carrying "r" (omitted
    when it equals the default, to keep the data clean)."""
    r = mv.get("r") if isinstance(mv, dict) else None
    if r is not None and default is not None and r == default:
        r = None
    if mv.get("orbit") or mv.get("path") or mv.get("pulse") \
            or r is not None:
        out = {"x": mv["x"], "y": mv["y"]}
        if mv.get("orbit"):
            out["orbit"] = dict(mv["orbit"])
        if mv.get("path"):
            out["path"] = {"pts": [list(pt) for pt in mv["path"]["pts"]],
                           "speed": mv["path"].get("speed", 60.0),
                           "phase": mv["path"].get("phase", 0.0),
                           "loop": mv["path"].get("loop") is True}
        if mv.get("pulse"):
            out["pulse"] = dict(mv["pulse"])
        if r is not None:
            out["r"] = r
        return out
    return (mv["x"], mv["y"])


# ----------------------------------------------------------------------
# CUSTOM-SHAPED PLANETS - a planet can be a polygon instead of a
# circle. The shape is stored as offsets from the planet's center,
# so it rides orbits and paths with the center. Gravity still pulls
# from the center (mu = GRAV_K * bounding_radius^2 * mass); the crash zone
# is the polygon itself (inside it, or within CRASH_PAD of an edge).
# ----------------------------------------------------------------------
def shape_abs_points(cx, cy, offsets):
    """Absolute polygon points of a shaped planet at (cx, cy)."""
    return [[cx + dx, cy + dy] for (dx, dy) in offsets]


def _scaled_poly(pts, cx, cy, factor):
    """Polygon points scaled about (cx, cy) - the repulsor ring and
    gravity well of a shaped planet."""
    return [[cx + (qx - cx) * factor, cy + (qy - cy) * factor]
            for (qx, qy) in pts]


def dist_to_poly(x, y, pts):
    """Distance from a point to a polygon: 0 inside, else the distance
    to the nearest edge."""
    if point_in_polygon(x, y, pts):
        return 0.0
    best = 1e18
    n = len(pts)
    for i in range(n):
        ax, ay = pts[i]
        bx, by = pts[(i + 1) % n]
        best = min(best, _seg_point_dist(ax, ay, bx, by, x, y))
    return best


def planet_surface_dist(x, y, planet):
    """Distance from (x, y) to a planet's surface: circles measure
    from the center minus the radius; shaped planets measure to the
    nearest edge of the polygon (0 inside)."""
    shape = planet[6] if len(planet) > 6 else None
    if shape:
        return dist_to_poly(x, y, shape)
    return math.hypot(x - planet[0], y - planet[1]) - planet[2]


def planet_crashed(x, y, planet):
    """True when the ship is inside a planet's crash zone."""
    shape = planet[6] if len(planet) > 6 else None
    if shape:
        if point_in_polygon(x, y, shape):
            return True
        return dist_to_poly(x, y, shape) < CRASH_PAD
    px, py, r = planet[0], planet[1], planet[2]
    return (x - px) ** 2 + (y - py) ** 2 < (r + CRASH_PAD) ** 2


def _norm_shape(raw):
    """Validate a custom planet shape: 3-12 offset points, each
    within +/-100 px of the center, a simple polygon with real area.
    Returns the cleaned offsets, or None when it is not a shape."""
    if not isinstance(raw, (list, tuple)):
        return None
    pts = []
    for q in raw[:SHAPE_MAX_PTS]:
        if not (isinstance(q, (list, tuple)) and len(q) == 2):
            return None
        try:
            dx, dy = float(q[0]), float(q[1])
        except (TypeError, ValueError):
            return None
        if not (math.isfinite(dx) and math.isfinite(dy)):
            return None
        pts.append([max(-100.0, min(100.0, dx)),
                    max(-100.0, min(100.0, dy))])
    pts = clean_poly(pts)
    if len(pts) < 3 or abs(polygon_area(pts)) < SHAPE_MIN_AREA:
        return None
    if not polygon_is_simple(pts):
        return None
    return pts


def _norm_pulse(raw):
    """A validated pulse dict {"period", "on", "phase"}, or None.
    period = full cycle in seconds (1..30), on = gravity-on seconds
    per cycle (0.5..period), phase = cycle offset (0..period)."""
    if not isinstance(raw, dict):
        return None
    try:
        period = float(raw.get("period", 4.0))
        on = float(raw.get("on", 2.0))
        phase = float(raw.get("phase", 0.0))
    except (TypeError, ValueError):
        return None
    if not all(math.isfinite(v) for v in (period, on, phase)):
        return None
    period = max(1.0, min(30.0, period))
    on = max(0.5, min(period, on))
    phase = max(0.0, min(period, phase))
    return {"period": round(period, 2), "on": round(on, 2),
            "phase": round(phase, 2)}


def pulse_on(pu, t):
    """True when a pulse spec is in its ON phase at time t. A spec
    of None / empty (no pulse) is always on. Defaults match the
    shared pulse default {"period": 4.0, "on": 2.0, "phase": 0.0}."""
    if not isinstance(pu, dict) or not pu:
        return True
    try:
        period = float(pu.get("period", 4.0))
        on = float(pu.get("on", 2.0))
        phase = float(pu.get("phase", 0.0))
    except (TypeError, ValueError):
        return True
    if period <= 0:
        return True
    return (t + phase) % period < on


def planet_snapshot(specs, t):
    """Planet tuples (x, y, r, mu, color, label, shape) at mission
    time t. Specs are dicts; a spec with an 'orbit' moves on its
    circle, a spec with a 'path' patrols its polyline (path wins if
    both). `shape` is the polygon's absolute points for a
    custom-shaped planet, else None."""
    out = []
    for sp in specs:
        if sp.get("path"):
            px, py = path_position(sp["path"]["pts"],
                                   sp["path"].get("speed", 60.0),
                                   sp["path"].get("phase", 0.0), t,
                                   loop=bool(sp["path"].get("loop")))
        elif sp.get("orbit"):
            orb = sp["orbit"]
            ang = orb["phase"] + orb["speed"] * t
            px = orb["cx"] + math.cos(ang) * orb["radius"]
            py = orb["cy"] + math.sin(ang) * orb["radius"]
        else:
            px, py = sp["x"], sp["y"]
        r = sp["r"]
        mu = GRAV_K * r * r * planet_mass(sp)
        if sp.get("repel"):
            mu = -mu   # repulsor: same strength, pushes instead of pulls
        if sp.get("pulse"):
            # gravity blinks: on for `on` seconds of each `period`,
            # off for the rest - the ship sails straight through
            # while it is off, so timing the launch matters
            pu = sp["pulse"]
            if (t + pu.get("phase", 0.0)) % pu.get("period", 4.0) \
                    >= pu.get("on", 2.0):
                mu = 0.0
        shape = None
        if sp.get("shape"):
            shape = shape_abs_points(px, py, sp["shape"])
        out.append((px, py, r, mu, sp["color"], sp["label"], shape))
    return out


def wormhole_step(x, y, wormholes, skip=-1, entries=None, t=0.0):
    """If (x, y) is inside a wormhole mouth, return the other end.
    skip is a pair index to ignore: the cooldown only blocks
    re-entering the pair just warped through (without it, a ship
    standing in the exit mouth would warp straight back). A
    different pair is never blocked, so two pairs side by side
    both work. `entries` is the parallel list of wormhole entries
    (plain tuples or per-mouth dicts): a mouth whose pulse is OFF
    at t cannot warp - a probe entering it stays put. Without
    entries every mouth is on. Returns (x, y, warped, pair)."""
    for k, (ax, ay, bx, by) in enumerate(wormholes):
        if k == skip:
            continue
        pu_a = pu_b = None
        if entries is not None and k < len(entries):
            e = entries[k]
            if isinstance(e, dict):
                a = e.get("a")
                b = e.get("b")
                pu_a = a.get("pulse") if isinstance(a, dict) else None
                pu_b = b.get("pulse") if isinstance(b, dict) else None
        wr = wormhole_r(entries[k]) \
            if entries is not None and k < len(entries) else WORMHOLE_RADIUS
        if (x - ax) ** 2 + (y - ay) ** 2 < wr ** 2:
            if pulse_on(pu_a, t):
                return bx, by, True, k
        if (x - bx) ** 2 + (y - by) ** 2 < wr ** 2:
            if pulse_on(pu_b, t):
                return ax, ay, True, k
    return x, y, False, -1


def predict_path(x, y, vx, vy, specs, target, t0=0.0, wormholes=(),
                 wh_cd=0.0, wh_pair=-1, steps=600, dt=1.0 / 60.0,
                 barriers=(), targets=None):
    """Simulate ahead; returns (points, outcome). Planet positions and
    wormholes are simulated too, so the preview stays honest on the
    moving levels. `targets` is the list of dock specs to check (all
    open docks); when omitted only `target` is checked."""
    points = [(x, y)]
    cd = wh_cd
    last_pair = wh_pair
    moving_b = any(_barrier_moves(b) for b in barriers)
    moving_wh = any(_wormhole_moves(w) for w in wormholes)
    dock_specs = targets if targets is not None else [target]
    for i in range(steps):
        t = t0 + (i + 1) * dt
        planets = planet_snapshot(specs, t)
        x, y, vx, vy = step_physics(x, y, vx, vy, planets, dt)
        cd = max(0.0, cd - dt)
        if wormholes:
            wh = wormholes_at(wormholes, t)
            x, y, warped, k = wormhole_step(
                x, y, wh, skip=last_pair if cd > 0.0 else -1,
                entries=wormholes, t=t)
            if warped:
                cd = WORMHOLE_COOLDOWN
                last_pair = k
                points.append(None)      # trail break at the jump
        if i % 3 == 0:
            points.append((x, y))
        outcome = check_hit(x, y, planets,
                            [mover_at(ds, t) for ds in dock_specs],
                            barriers_at(barriers, t) if barriers else (),
                            dock_pulses=[ds.get("pulse")
                                         if isinstance(ds, dict) else None
                                         for ds in dock_specs],
                            barrier_pulses=[
                                b.get("pulse") if isinstance(b, dict)
                                else None for b in barriers],
                            t=t,
                            dock_radii=[dock_r(ds) for ds in dock_specs])
        if outcome:
            points.append((x, y))
            return points, outcome
    return points, "flying"


def level_specs(lv):
    """Normalize a level dict's planets (tuples or dicts) to spec dicts."""
    specs = []
    for p in lv["planets"]:
        if isinstance(p, dict):
            sp = {"x": p["x"], "y": p["y"], "r": p["r"],
                  "color": p["color"], "label": p["label"]}
            if p.get("orbit"):
                sp["orbit"] = dict(p["orbit"])
            if p.get("path"):
                sp["path"] = {"pts": [list(q) for q in p["path"]["pts"]],
                              "speed": p["path"].get("speed", 60.0),
                              "phase": p["path"].get("phase", 0.0),
                              "loop": p["path"].get("loop") is True}
            if p.get("repel"):
                sp["repel"] = True
            if p.get("mass") is not None:
                # a mass of 1.0 is the default and is dropped, so
                # old levels and codes without one behave exactly
                # as before; anything else is clamped and rounded
                # to hundredths here, the one normalization point
                m = round(_clamp_r(p["mass"], MASS_MIN, MASS_MAX,
                                   MASS_DEFAULT), 2)
                if m != MASS_DEFAULT:
                    sp["mass"] = m
            if p.get("pulse"):
                pulse = _norm_pulse(p["pulse"])
                if pulse is not None:
                    sp["pulse"] = pulse
            if p.get("shape"):
                shape = _norm_shape(p["shape"])
                if shape is not None:
                    sp["shape"] = shape
                    # the bounding radius is the shape: gravity and
                    # the crash zone both follow it
                    sp["r"] = max(PLANET_R_MIN, min(PLANET_R_MAX, max(
                        math.hypot(dx, dy) for dx, dy in shape)))
        else:
            px, py, r, _mu, color, label = p
            sp = {"x": px, "y": py, "r": r, "color": color, "label": label}
        specs.append(sp)
    return specs


def level_wormholes(lv):
    """A level's wormhole pairs: plain 4-tuples stay plain; dicts
    become moving pairs (orbit/path). Malformed entries are dropped."""
    out = []
    for w in lv.get("wormholes", []):
        n = _norm_wormhole(w)
        if n is not None:
            out.append(n)
    return out


def _wormhole_moves(entry):
    """True when a wormhole entry has a moving mouth: either mouth
    rides an orbit or a path. One mouth can move while the other
    sits still, or both can move on their own routes."""
    if not isinstance(entry, dict):
        return False
    for mouth in ("a", "b"):
        mv = entry.get(mouth)
        if isinstance(mv, dict) and (mv.get("orbit") or mv.get("path")):
            return True
    return False


def _wormhole_base(entry):
    """The stored (t=0) 4-tuple of a wormhole entry, plain or moving."""
    return wormhole_at(entry, 0.0)


def wormhole_at(entry, t):
    """A wormhole pair's 4-tuple at mission time t: each mouth is
    evaluated on its own mover, so one mouth can orbit while the
    other sits still, or both can move on different routes."""
    if isinstance(entry, dict):
        ax, ay = mover_at(entry["a"], t)
        bx, by = mover_at(entry["b"], t)
        return (ax, ay, bx, by)
    return tuple(entry)


def wormholes_at(specs, t):
    """Every wormhole pair at mission time t."""
    return [wormhole_at(w, t) for w in specs]


def _norm_wormhole(entry):
    """A wormhole entry normalized: a plain 4-tuple stays one; a dict
    with movers "a" and "b" becomes a per-mouth pair dict (a mouth
    with no motion is a plain {"x","y"}). A pair with no moving
    mouth becomes a plain 4-tuple, unless it carries a resized
    "r" - then it stays a dict so the size survives. Returns None
    when malformed."""
    if isinstance(entry, dict):
        if "a" not in entry or "b" not in entry:
            return None
        try:
            a = _code_mover(entry["a"], "wormhole A")
            b = _code_mover(entry["b"], "wormhole B")
        except ValueError:
            return None
        a = normalize_mover(a)
        b = normalize_mover(b)
        r = None
        if entry.get("r") is not None:
            r = _clamp_r(entry["r"], WORMHOLE_R_MIN, WORMHOLE_R_MAX,
                         WORMHOLE_RADIUS)
            if r == WORMHOLE_RADIUS:
                r = None
        if not (a.get("orbit") or a.get("path")
                or b.get("orbit") or b.get("path")
                or a.get("pulse") or b.get("pulse")):
            ax, ay = mover_at(a, 0.0)
            bx, by = mover_at(b, 0.0)
            if r is not None:
                return {"a": {"x": ax, "y": ay},
                        "b": {"x": bx, "y": by}, "r": r}
            return (ax, ay, bx, by)
        out = {"a": a, "b": b}
        if r is not None:
            out["r"] = r
        return out
    if isinstance(entry, (list, tuple)) and len(entry) == 4:
        try:
            return tuple(float(v) for v in entry)
        except (TypeError, ValueError):
            return None
    return None


def _wormhole_copy(entry):
    """A deep copy of a wormhole entry (plain tuple or per-mouth dict)."""
    if isinstance(entry, dict):
        out = {"a": normalize_mover(entry["a"]),
               "b": normalize_mover(entry["b"])}
        if "r" in entry:
            out["r"] = entry["r"]
        return out
    return list(entry)


def _wormhole_to_code(entry):
    """A wormhole for a share code: a plain 4-element list, or a dict
    with a mover per mouth (a plain [x, y] when that mouth is
    static, a dict with its orbit/path when it moves). A resized
    pair also carries "r" (omitted when it equals the default)."""
    if isinstance(entry, dict):
        out = {"a": _mover_to_code(entry["a"]),
               "b": _mover_to_code(entry["b"])}
        r = entry.get("r")
        if r is not None and r != WORMHOLE_RADIUS:
            out["r"] = r
        return out
    return list(entry)


def level_starts(lv):
    """A level's start pads as a list of mover dicts. Old levels
    carry a single "start"; new ones carry "starts". At least one
    pad, at most STARTS_MAX."""
    raw = lv.get("starts")
    if isinstance(raw, list) and raw:
        out = [normalize_mover(s) for s in raw[:STARTS_MAX]]
    else:
        out = [normalize_mover(lv.get("start", (80, 300)))]
    return out or [normalize_mover((80, 300))]


def level_targets(lv):
    """A level's docks as a list of mover dicts. Old levels carry
    a single "target"; new ones carry "targets"."""
    raw = lv.get("targets")
    if isinstance(raw, list) and raw:
        out = [normalize_mover(t) for t in raw[:DOCKS_MAX]]
    else:
        out = [normalize_mover(lv.get("target", (880, 300)))]
    return out or [normalize_mover((880, 300))]


def level_probes(lv):
    """How many probes spawn (1..number of pads). Fewer probes
    than pads means the spawn pads are picked at random."""
    try:
        n = int(lv.get("probes", 1))
    except (TypeError, ValueError, OverflowError):
        n = 1
    return max(1, min(len(level_starts(lv)), n))


def level_probe_par(lv):
    """Least probes that must dock to complete the level: at least
    1, at most the number of docks and the number of probes."""
    try:
        n = int(lv.get("probe_par", 1))
    except (TypeError, ValueError, OverflowError):
        n = 1
    return max(1, min(len(level_targets(lv)), level_probes(lv), n))


def level_probe_mode(lv):
    """A level's probe mode: "seq" (one at a time) or "sim" (all
    at once). Anything else, and single-probe levels, read as seq."""
    m = lv.get("probe_mode", PROBE_MODE_SEQ)
    if m not in (PROBE_MODE_SEQ, PROBE_MODE_SIM):
        return PROBE_MODE_SEQ
    if level_probes(lv) <= 1:
        return PROBE_MODE_SEQ
    return m


# ----------------------------------------------------------------------
# LEVEL SHARING - a level becomes a short text code (compressed JSON,
# base64) that players can send to each other. Paste a code and the
# level is saved with your custom levels. Imported codes are fully
# validated and clamped, so a bad or hostile code can't break the game.
# ----------------------------------------------------------------------
LEVEL_CODE_PREFIX = "ORBITAL1:"


def _mover_to_code(value, default=None):
    """A start/target for a share code: a plain [x, y] when static,
    a dict with its orbit/path when it moves. A resized mover also
    becomes a dict carrying "r" (omitted when it equals the
    default, to keep codes clean)."""
    mv = normalize_mover(value)
    r = mv.get("r")
    if r is not None and default is not None and r == default:
        r = None
    if mv.get("orbit") or mv.get("path") or mv.get("pulse") \
            or r is not None:
        out = {"x": mv["x"], "y": mv["y"]}
        if mv.get("orbit"):
            out["orbit"] = mv["orbit"]
        if mv.get("path"):
            out["path"] = mv["path"]
        if mv.get("pulse"):
            out["pulse"] = dict(mv["pulse"])
        if r is not None:
            out["r"] = r
        return out
    return [mv["x"], mv["y"]]


def level_to_code(lv):
    payload = {"name": str(lv["name"]), "sub": str(lv.get("sub", "")),
               "starts": [_mover_to_code(s, PAD_RADIUS)
                          for s in level_starts(lv)],
               "targets": [_mover_to_code(t, DOCK_RADIUS)
                           for t in level_targets(lv)],
               "par": int(lv["par"]), "max_burns": int(lv["max_burns"]),
               "planets": [{"x": p["x"], "y": p["y"], "r": p["r"],
                            "color": p.get("color", "#3fa7ff"),
                            "label": p.get("label", ""),
                            **({"orbit": p["orbit"]} if "orbit" in p else {}),
                            **({"path": p["path"]} if "path" in p else {}),
                            **({"repel": True} if p.get("repel") else {}),
                            **({"mass": p["mass"]}
                               if p.get("mass") not in (None, 1.0) else {}),
                            **({"pulse": p["pulse"]} if p.get("pulse") else {}),
                            **({"shape": p["shape"]} if p.get("shape") else {})}
                           for p in level_specs(lv)],
               "cores": [_pickup_out(c, CORE_RADIUS)
                         for c in lv["cores"]],
               "fuel": [_pickup_out(f, FUEL_RADIUS)
                        for f in lv.get("fuel", [])],
               "wormholes": [_wormhole_to_code(w)
                            for w in level_wormholes(lv)],
               "barriers": [_barrier_to_code(b)
                            for b in level_barriers(lv)]}
    if lv.get("core_order"):
        payload["core_order"] = True
    if level_probes(lv) > 1:
        payload["probes"] = level_probes(lv)
    if level_probe_par(lv) > 1:
        payload["probe_par"] = level_probe_par(lv)
    if level_probe_mode(lv) == PROBE_MODE_SIM:
        payload["probe_mode"] = PROBE_MODE_SIM
    if lv.get("time_limit", FLIGHT_TIMEOUT) != FLIGHT_TIMEOUT:
        payload["time_limit"] = float(lv["time_limit"])
    raw = json.dumps(payload, separators=(",", ":"),
                     sort_keys=True).encode("utf-8")
    return LEVEL_CODE_PREFIX + base64.urlsafe_b64encode(
        zlib.compress(raw, 9)).decode("ascii")


def _code_num(value, lo, hi, what):
    try:
        v = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{what} is not a number")
    if not math.isfinite(v):
        raise ValueError(f"{what} is not a finite number")
    return max(lo, min(hi, v))


def _code_point(value, what):
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError(f"{what} is malformed")
    return (_code_num(value[0], 0, WIDTH, what + " x"),
            _code_num(value[1], 0, HEIGHT, what + " y"))


def _code_orbit(orb):
    """A validated orbit dict, or None when it is not one."""
    if not isinstance(orb, dict):
        return None
    return {
        "cx": _code_num(orb.get("cx"), 0, WIDTH, "orbit cx"),
        "cy": _code_num(orb.get("cy"), 0, HEIGHT, "orbit cy"),
        "radius": _code_num(orb.get("radius"), 0, 400, "orbit radius"),
        "speed": _code_num(orb.get("speed"), -2, 2, "orbit speed"),
        "phase": _code_num(orb.get("phase"), -7, 7, "orbit phase")}


def _code_path(pth):
    """A validated path dict, or None when it is not one."""
    if not isinstance(pth, dict) or not isinstance(pth.get("pts"), list) \
            or len(pth["pts"]) < 2:
        return None
    path = {
        "pts": [[_code_num(q[0], 0, WIDTH, "path x"),
                 _code_num(q[1], 0, HEIGHT, "path y")]
                for q in pth["pts"][:20]
                if isinstance(q, (list, tuple)) and len(q) == 2],
        "speed": _code_num(pth.get("speed", 60), 5, 300, "path speed"),
        "phase": _code_num(pth.get("phase", 0), 0, 1, "path phase")}
    if pth.get("loop") is True:
        path["loop"] = True
    if len(path["pts"]) < 2:
        return None
    return path


def _code_mover(value, what):
    """A start/target from a code: a plain [x, y] point, or a dict
    with an orbit/path (a moving pad or dock). Returns a mover dict
    when it moves, else a plain (x, y) tuple. A dict may also carry
    a resized "r" (validated against the kind's bounds - a bad
    radius rejects the code); a resized mover stays a dict even
    when it does not move, so the size survives."""
    if isinstance(value, dict):
        mv = {"x": _code_num(value.get("x"), 0, WIDTH, what + " x"),
              "y": _code_num(value.get("y"), 0, HEIGHT, what + " y")}
        orb = _code_orbit(value.get("orbit"))
        if orb is not None:
            mv["orbit"] = orb
        pth = _code_path(value.get("path"))
        if pth is not None:
            mv["path"] = pth
        pulse = _norm_pulse(value.get("pulse"))
        if pulse is not None:
            mv["pulse"] = pulse
        if "r" in value:
            # bounds (and the default) depend on what this mover is;
            # wormhole mouths have no per-mouth radius, so one there
            # is ignored
            if what.startswith("start"):
                lo, hi, default = PAD_R_MIN, PAD_R_MAX, PAD_RADIUS
            elif what.startswith("target"):
                lo, hi, default = DOCK_R_MIN, DOCK_R_MAX, DOCK_RADIUS
            elif what.startswith("core"):
                lo, hi, default = CORE_R_MIN, CORE_R_MAX, CORE_RADIUS
            elif what.startswith("fuel"):
                lo, hi, default = FUEL_R_MIN, FUEL_R_MAX, FUEL_RADIUS
            else:
                lo = hi = default = None
            if lo is not None:
                r = _valid_r(value["r"], lo, hi, what + " radius")
                if r != default:
                    mv["r"] = r
        if what.startswith(("core", "fuel")) and "rotation" in value:
            rotation = _code_num(value["rotation"], -360, 360,
                                 what + " rotation") % 360.0
            rotation = round(rotation, 2)
            if rotation and rotation < 360.0:
                mv["rotation"] = rotation
        if what.startswith("core") and "numbered" in value:
            # a core may be one of the level's numbered cores: a
            # stored number (an int 1..24), or legacy boolean True
            # (the resolver numbers it in list order); anything
            # else rejects the code
            n = value["numbered"]
            if n is True:
                mv["numbered"] = True
            elif n is False:
                pass  # explicitly unnumbered: accepted, dropped
            elif isinstance(n, int) and not isinstance(n, bool) \
                    and 1 <= n <= 24:
                mv["numbered"] = n
            else:
                raise ValueError(what + " numbered must be true or "
                                 "an integer 1-24")
        if "orbit" in mv or "path" in mv or "pulse" in mv \
                or "r" in mv or "rotation" in mv or "numbered" in mv:
            return mv
        return (mv["x"], mv["y"])
    return _code_point(value, what)


def code_to_level(code):
    """Decode and validate a share code. Returns a level dict in the
    same shape the editor saves, or raises ValueError."""
    s = "".join(str(code).split())
    if len(s) > 20000:
        raise ValueError("that code is far too long")
    if not s.startswith(LEVEL_CODE_PREFIX):
        raise ValueError("that doesn't look like an Orbital level code "
                         "(it should start with " + LEVEL_CODE_PREFIX + ")")
    body = s[len(LEVEL_CODE_PREFIX):]
    body += "=" * (-len(body) % 4)
    try:
        raw = zlib.decompress(base64.urlsafe_b64decode(body.encode("ascii")))
        data = json.loads(raw.decode("utf-8"))
    except Exception:
        raise ValueError("the code is corrupted or incomplete")
    if not isinstance(data, dict):
        raise ValueError("the code doesn't contain a level")
    for field in ("planets", "cores", "wormholes", "barriers", "fuel"):
        if field in data and not isinstance(data[field], list):
            raise ValueError(f"the code's {field} are malformed")

    name = str(data.get("name", "Shared mission"))[:60].strip() \
        or "Shared mission"
    sub = str(data.get("sub", ""))[:120]
    # new codes carry "starts"/"targets" lists; old codes carry a
    # single "start"/"target" - both read the same way
    raw_starts = data.get("starts")
    if isinstance(raw_starts, list) and raw_starts:
        starts = [_code_mover(s, "start")
                  for s in raw_starts[:STARTS_MAX]]
    else:
        starts = [_code_mover(data.get("start"), "start")]
    raw_targets = data.get("targets")
    if isinstance(raw_targets, list) and raw_targets:
        targets = [_code_mover(t, "target")
                   for t in raw_targets[:DOCKS_MAX]]
    else:
        targets = [_code_mover(data.get("target"), "target")]
    start = starts[0]
    target = targets[0]
    par = int(_code_num(data.get("par", 2), 1, 20, "par"))
    burns = int(_code_num(data.get("max_burns", 4), 2, 20, "max burns"))
    burns = max(par, burns)
    probes = int(_code_num(data.get("probes", 1), 1, STARTS_MAX,
                           "probes"))
    probes = max(1, min(len(starts), probes))
    probe_par = int(_code_num(data.get("probe_par", 1), 1, DOCKS_MAX,
                              "probe par"))
    probe_par = max(1, min(len(targets), probes, probe_par))
    probe_mode = data.get("probe_mode", PROBE_MODE_SEQ)
    if probe_mode not in (PROBE_MODE_SEQ, PROBE_MODE_SIM):
        probe_mode = PROBE_MODE_SEQ

    planets = []
    for i, p in enumerate(data.get("planets", [])[:24]):
        if not isinstance(p, dict):
            raise ValueError("a planet in the code is malformed")
        color = str(p.get("color", ""))
        if not (len(color) == 7 and color.startswith("#") and
                all(ch in "0123456789abcdefABCDEF" for ch in color[1:])):
            color = PLANET_COLORS[i % len(PLANET_COLORS)]
        planet = {"x": _code_num(p.get("x"), 0, WIDTH, "planet x"),
                  "y": _code_num(p.get("y"), 0, HEIGHT, "planet y"),
                  "r": _code_num(p.get("r"), PLANET_R_MIN, PLANET_R_MAX,
                                 "planet radius"),
                  "color": color,
                  "label": str(p.get("label", ""))[:18]}
        if p.get("repel") is True:
            planet["repel"] = True
        if p.get("mass") is not None:
            # a bad mass rejects the code, like a bad radius
            m = _valid_r(p["mass"], MASS_MIN, MASS_MAX, "planet mass")
            if round(m, 2) != MASS_DEFAULT:
                planet["mass"] = round(m, 2)
        pulse = _norm_pulse(p.get("pulse"))
        if pulse is not None:
            planet["pulse"] = pulse
        orb = _code_orbit(p.get("orbit"))
        if orb is not None:
            planet["orbit"] = orb
        pth = _code_path(p.get("path"))
        if pth is not None:
            planet["path"] = pth
        shape = _norm_shape(p.get("shape"))
        if shape is not None:
            planet["shape"] = shape
            planet["r"] = max(PLANET_R_MIN, min(PLANET_R_MAX, max(
                math.hypot(dx, dy) for dx, dy in shape)))
        planets.append(planet)

    cores = [_code_mover(c, "core") for c in data.get("cores", [])[:24]]

    fuel = [_code_mover(f, "fuel")
            for f in data.get("fuel", [])[:FUEL_MAX]]

    wormholes = []
    for w in data.get("wormholes", [])[:8]:
        if isinstance(w, dict):
            # a per-mouth pair: each mouth is a mover
            if "a" not in w or "b" not in w:
                raise ValueError("a wormhole in the code is malformed")
            try:
                a = _code_mover(w["a"], "wormhole A")
                b = _code_mover(w["b"], "wormhole B")
            except ValueError:
                raise ValueError("a wormhole in the code is malformed")
            pair = {"a": a, "b": b}
            if "r" in w:
                pair["r"] = _valid_r(w["r"], WORMHOLE_R_MIN,
                                     WORMHOLE_R_MAX, "wormhole radius")
            n = _norm_wormhole(pair)
            if n is None:
                raise ValueError("a wormhole in the code is malformed")
            if isinstance(n, dict):
                # a mouth orbit must stay in the field: a warp to
                # an off-field mouth strands the probe
                for mv in (n["a"], n["b"]):
                    orb = mv.get("orbit") if isinstance(mv, dict) else None
                    if orb is not None and (
                            orb["cx"] - orb["radius"] < 0
                            or orb["cx"] + orb["radius"] > WIDTH
                            or orb["cy"] - orb["radius"] < 0
                            or orb["cy"] + orb["radius"] > HEIGHT):
                        raise ValueError(
                            "a wormhole orbit in the code leaves "
                            "the field")
            wormholes.append(n)
            continue
        if not isinstance(w, (list, tuple)) or len(w) != 4:
            raise ValueError("a wormhole in the code is malformed")
        wormholes.append((_code_num(w[0], 0, WIDTH, "wormhole x"),
                          _code_num(w[1], 0, HEIGHT, "wormhole y"),
                          _code_num(w[2], 0, WIDTH, "wormhole x"),
                          _code_num(w[3], 0, HEIGHT, "wormhole y")))

    # a core or fuel canister too close to a wormhole mouth is
    # uncollectable - the warp swallows the ship before it can reach
    # the pickup - so a code that puts one there is rejected, the
    # same rule the editor's Core tool enforces: the gap must exceed
    # wormhole_r + pickup_r + 5 px (41 px at the default sizes).
    # Checked at the mouths' t=0 positions, moving mouths included.
    for c in cores:
        if _wormhole_pickup_need(*_pickup_pos(c, 0.0), wormholes,
                                 core_r(c)) is not None:
            raise ValueError("a core in the code sits on a wormhole mouth")
    for f in fuel:
        if _wormhole_pickup_need(*_pickup_pos(f, 0.0), wormholes,
                                 fuel_r(f)) is not None:
            raise ValueError("a fuel canister in the code sits on a wormhole mouth")

    raw_barriers = []
    for b in data.get("barriers", [])[:BARRIER_MAX]:
        if isinstance(b, dict):
            raw_poly = b.get("poly", [])
            if not isinstance(raw_poly, (list, tuple)):
                raise ValueError("a barrier in the code is malformed")
            pts = [[_code_num(q[0], 0, WIDTH, "barrier x"),
                    _code_num(q[1], 0, HEIGHT, "barrier y")]
                   for q in raw_poly[:BARRIER_MAX_PTS]
                   if isinstance(q, (list, tuple)) and len(q) == 2]
            entry = {"poly": pts}
            label = str(b.get("label", ""))[:18]
            if label:
                entry["label"] = label
            pulse = _norm_pulse(b.get("pulse"))
            if pulse is not None:
                entry["pulse"] = pulse
            orb = _code_orbit(b.get("orbit"))
            if orb is not None:
                entry["orbit"] = orb
            pth = _code_path(b.get("path"))
            if pth is not None:
                entry["path"] = pth
            if "path" in entry:
                entry.pop("orbit", None)   # one motion type, path wins
            raw_barriers.append(entry)
            continue
        if not isinstance(b, (list, tuple)):
            raise ValueError("a barrier in the code is malformed")
        pts = [[_code_num(q[0], 0, WIDTH, "barrier x"),
                _code_num(q[1], 0, HEIGHT, "barrier y")]
               for q in b[:BARRIER_MAX_PTS]
               if isinstance(q, (list, tuple)) and len(q) == 2]
        raw_barriers.append(pts)
    barriers = level_barriers({"barriers": raw_barriers,
                               "start": start, "target": target})

    lv = {"name": name, "sub": sub, "start": start, "target": target,
          "starts": starts, "targets": targets,
          "probes": probes, "probe_par": probe_par,
          "probe_mode": probe_mode,
          "par": par, "max_burns": burns, "planets": planets,
          "cores": cores, "fuel": fuel,
          "wormholes": wormholes, "barriers": barriers}
    if data.get("core_order") is True:
        lv["core_order"] = True
    if data.get("time_limit") is not None:
        lv["time_limit"] = float(_code_num(data.get("time_limit"),
                                           10, 120, "time limit"))
    return lv


# ----------------------------------------------------------------------
# SOUND - tiny threaded beeper (Windows winsound; silent elsewhere).
# Sequences mirror the web edition's WebAudio beeps.
# ----------------------------------------------------------------------
class Beeper:
    def __init__(self):
        self.enabled = True
        try:
            import winsound
            self._winsound = winsound
        except Exception:
            self._winsound = None

    def play(self, notes):
        """notes: list of (freq Hz, ms). Plays in a thread so the game
        loop never stalls."""
        if not self.enabled or self._winsound is None:
            return
        def run():
            for freq, ms in notes:
                try:
                    self._winsound.Beep(freq, ms)
                except Exception:
                    break
        threading.Thread(target=run, daemon=True).start()

    def launch(self):
        self.play([(180, 130), (340, 120)])

    def burn(self):
        self.play([(220, 120)])

    def core(self):
        self.play([(920, 90)])

    def warp(self):
        self.play([(1200, 70), (600, 70), (300, 110)])

    def flyby(self):
        self.play([(660, 60)])

    def win(self):
        self.play([(523, 120), (659, 120), (784, 220)])

    def lose(self):
        self.play([(196, 160), (147, 260)])


# ----------------------------------------------------------------------
# GAME
# ----------------------------------------------------------------------
# The editor help text, shown in a window from the Help button -
# it used to live as a permanent label under the editor bar, where
# it ate a tall strip of the editor window on every level.
EDITOR_HELP_TEXT = (
    "Drag planets to move them - wheel over a planet "
    "resizes it - wormholes go in pairs (A, then B). "
    "Select tool: click anything to select it (planet, pad, "
    "dock, core, fuel, wormhole, wall), drag it to move it, "
    "click empty space to deselect, Delete removes it. "
    "Shift+click adds an item to the selection or takes it "
    "out again, and dragging moves everything selected at "
    "once. Drag a box on empty space to select everything "
    "inside it (Shift+drag adds to the selection instead of "
    "replacing it). "
    "Pad and Dock tools add extra pads and docks (up to 4 "
    "each) - the Probes row below sets how many probes spawn, "
    "how many must dock (probe par), and whether they fly one "
    "at a time or all at once. "
    "Orbit tool: click a planet, then its center point; "
    "wheel = orbit size, Shift+wheel = speed. "
    "Shift+click a planet (Planet tool) toggles REPEL: "
    "an orange dashed ring means it pushes instead of pulls. "
    "Path tool: click a planet, then click waypoints to "
    "build its route (2 points = a straight patrol line, "
    "more = a custom path); click the planet again to "
    "finish, wheel over a pathed planet = path speed. "
    "Shift+click a pathed planet (Path tool) toggles LOOP: "
    "it rides the route in a circle, back to the start, "
    "like an orbit, instead of ping-ponging. "
    "Orbit and Path also work on the PAD and the DOCK: "
    "click one to arm it, then click its center or "
    "waypoints - the pad and the dock can move too. "
    "Orbit and Path also work on BARRIERS: click a wall "
    "to arm it, then click its orbit center or waypoints "
    "- the wall slides along, and the ship crashes into "
    "it wherever it is. "
    "Orbit and Path also work on CORES and FUEL: click one "
    "to arm it, then click its center or waypoints - the "
    "pickup rides along, and the ship collects it wherever "
    "it is. "
    "Orbit and Path also work on WORMHOLES, one mouth at a "
    "time: click a mouth to arm it, then click its center or "
    "waypoints - that mouth moves on its own while the other "
    "stays put, and the ship warps through them wherever "
    "they are. "
    "Shape tool: click corners to draw a custom-shaped "
    "planet, then click the first corner again (or release "
    "Shift) to close it - wheel over it scales the shape. "
    "Fuel tool: click to place a fuel canister (+1 burn "
    "when the probe flies through it), click one to remove it. "
    "Barrier tool: drag a rectangle to make a solid wall "
    "(the ship crashes into it), or hold Shift and click "
    "to lay down polygon corners, then release Shift to "
    "close the shape - a barrier needs 3 corners and a "
    "real area, so a line makes nothing. "
    "Del Bar tool works the same way but cuts barrier out "
    "instead: drag a rectangle over part of a wall to cut "
    "it away, or Shift+click a shape - cutting a smaller "
    "shape out of the middle of a big one leaves a ring. "
    "Double-click a planet or a barrier to rename it. "
    "Ctrl+Z undoes the last change, Ctrl+Y redoes it. "
    "Copy, Paste and Duplicate (Copy/Paste/Duplicate buttons, or "
    "Ctrl+C / Ctrl+V / Ctrl+D): copy the selected items (one or "
    "many), then paste copies a little to the side - Duplicate "
    "does both in one step. A "
    "pasted planet gets a fresh name, a pasted core collects in "
    "any order, and each kind stops at its own cap. "
    "Numbered (Probes row): tick it with a core selected and that "
    "core takes the next number in sequence - numbered cores must "
    "be collected in that order, the number shows on each one, "
    "and touching one out of order says which core comes first. "
    "Number all numbers every core 1, 2, 3 in list order; Clear "
    "numbers removes all numbering. Cores left unnumbered can be "
    "collected any time. "
    "Pulse tool: click a planet, pad, dock, core, fuel, "
    "wormhole mouth, or barrier to make it blink on and off "
    "(2 seconds on, 2 off by default) - wheel over a pulsing "
    "one = on-time, Shift+wheel = cycle length. "
    "Orbit and Path boxes set the speed of the "
    "selected planet or the pad/dock - the wheel does the "
    "same thing, hovered over the thing with the Orbit or "
    "Path tool active. "
    "Rotate tool: shaped planets, barriers, core icons, and fuel "
    "icons turn around their own center. The Deg box sets the turn "
    "(15 degrees by default; Shift+click turns it back); the wheel "
    "over one does the same. Moving planets, pads and docks turn "
    "their routes around their centers; wormhole pairs turn around "
    "their middle. Orbit/Path controls set pickup movement separately. "
    "Round planets and still pads/docks have no shape to turn. "
    "Size box: with the Sel tool, the wheel over a pad, dock, "
    "core, fuel canister or wormhole resizes it (Shift+wheel "
    "is 10 px a turn), or type its radius in the box. "
    "Mass box: with the Sel tool, select a planet (round or "
    "shaped) and type its gravity multiplier (0.1 to 10.0, "
    "1.0 is normal) - a heavier planet pulls harder, and a "
    "repulsor pushes harder, without looking any bigger. "
    "With several items selected, the Size, Mass, Orbit, "
    "Path and Pulse boxes change every selected item that "
    "has that property, and the Sel wheel resizes them all.")


class OrbitalGame:
    def __init__(self, root):
        self.root = root
        root.title("Orbital - gravity slingshot puzzles")
        root.configure(bg="#0b1020")   # gaps (if any) match the UI, never white
        root.resizable(False, False)  # fixed layout: resizing must not move anything
        # 1 point = 1 pixel for every font, whatever the display DPI:
        # the layout is designed in pixels and the slider + typeable
        # boxes below are the one and only scaling mechanism.
        root.tk.call("tk", "scaling", 1.0)
        self.beeper = Beeper()
        self.save = self.load_save()
        settings = self.save["settings"]
        self.S = float(settings["scale"])
        self.T = float(settings["text_scale"])
        # Every widget without an explicit font (all the buttons, the
        # pager arrows, spinboxes, the name entry) uses TkDefaultFont -
        # size it from the window scale too, so at 1.5x ALL the text
        # grows, not just the headings.
        tkfont.nametofont("TkDefaultFont").configure(size=self.FS(10))
        self.mode = "play"           # play | editor
        self.editor = None
        self._ed_undo = []           # editor snapshots for Ctrl+Z
        self._ed_redo = []           # editor snapshots for Ctrl+Y
        self._ed_clipboard = None    # editor clipboard: [(kind, item)]
                                     # for Copy / Paste / Duplicate
        self._ed_box_synced = {}     # box name -> selection key the
                                     # box was last synced for, so a
                                     # commit never writes a value
                                     # that belongs to another
                                     # selection (see _ed_box_stale)
        self._box_committed = {}     # box name -> text of the value
                                     # last written into it: the typing
                                     # indicator's baseline (see
                                     # _box_key_typed)
        self._box_vars = {}          # box name -> StringVar tracing
                                     # the box's text (see
                                     # _box_bind_typing)
        self._box_writing = set()    # box names being written
                                     # programmatically by
                                     # _box_set_text: the trace stays
                                     # quiet while they are written
        self.session_levels = []     # generated missions (not persisted)
        self._open_dialogs = {}      # key -> open Toplevel, so each
        # dialog button opens at most one window (see _dialog_window)
        self._playtest_pos = None    # slot in session_levels of the
        # current playtest level (None: no playtest yet this edit)

        self.hud1 = tk.Label(root, font=("Consolas", self.FS(13), "bold"),
                             anchor="w", bg="#0b1020", fg=COLORS["text"],
                             # wraplength caps this long one-line
                             # readout: at big text sizes it wraps to
                             # a second line instead of widening the
                             # window (same trick as the stats label
                             # below) - without it the "Intro" tag at
                             # the end of a long header was cut off
                             wraplength=int(950 * self.S))
        self.hud1.pack(fill="x")
        self.hud2 = tk.Label(root, font=("Consolas", self.FS(11)), anchor="w",
                             bg="#0b1020", fg=COLORS["dim"],
                             # wraplength caps this long one-line
                             # readout, same as hud1 and stats: a long
                             # message (delete confirmations) used to
                             # widen the window past the field, and a
                             # refit after it kept the wider window.
                             wraplength=int(950 * self.S))
        self.hud2.pack(fill="x")
        self.canvas = tk.Canvas(root, width=int(WIDTH * self.S),
                                height=int(HEIGHT * self.S),
                                bg=COLORS["bg"], highlightthickness=0)
        self.canvas.pack()
        # wraplength caps this long one-line readout: at big text sizes
        # it wraps to a second line instead of widening the window
        # (same trick as the editor hint below).
        self.stats = tk.Label(root, font=("Consolas", self.FS(11)), anchor="w",
                              bg="#0b1020", fg=COLORS["text"],
                              wraplength=int(950 * self.S))
        self.stats.pack(fill="x")

        # sliders + toggles row (as in the web edition)
        row = tk.Frame(root, bg="#0b1020")
        row.pack(fill="x")
        tk.Label(row, text="Angle", bg="#0b1020", fg=COLORS["dim"],
                 font=("Consolas", self.FS(10))).pack(side="left", padx=(8, 2))
        self.angle_var = tk.DoubleVar(value=0)
        self.angle_scale = tk.Scale(
            row, from_=-180, to=180, resolution=0.01,
            orient="horizontal",
            length=int(210 * self.S),
            variable=self.angle_var, command=self._slider_moved,
            bg="#0b1020", fg=COLORS["text"], highlightthickness=0,
            troughcolor="#16213c", takefocus=0, showvalue=False)
        self.angle_scale.pack(side="left")
        # The angle readout is a box you can type into, to the
        # hundredth of a degree (-180.00..180.00, out of range
        # clamps, bad text resets to the current aim) - the same
        # pattern as the Window/Text scale boxes. The slider
        # follows the box and the box follows the slider.
        self.angle_entry = tk.Entry(row, width=7, bg="#16213c",
                                    fg=COLORS["text"],
                                    insertbackground="#dbe7ff",
                                    relief="flat",
                                    font=("Consolas", self.FS(10)))
        self.angle_entry.pack(side="left", padx=(2, 0))
        self._box_set_text(self.angle_entry, "angle", "0.00")
        self._box_bind_typing(self.angle_entry, "angle")
        self.angle_entry.bind("<FocusOut>",
                              lambda _e: self._angle_box_changed())
        self.angle_entry.bind("<Return>",
                              lambda _e: self._angle_box_changed())
        tk.Label(row, text="Power", bg="#0b1020", fg=COLORS["dim"],
                 font=("Consolas", self.FS(10))).pack(side="left", padx=(10, 2))
        self.power_var = tk.DoubleVar(value=150)
        self.power_scale = tk.Scale(
            row, from_=POWER_MIN, to=POWER_MAX, resolution=0.01,
            orient="horizontal",
            length=int(210 * self.S),
            variable=self.power_var, command=self._slider_moved,
            bg="#0b1020", fg=COLORS["text"], highlightthickness=0,
            troughcolor="#16213c", takefocus=0, showvalue=False)
        self.power_scale.pack(side="left")
        # Same typeable box for power (40.00..240.00).
        self.power_entry = tk.Entry(row, width=6, bg="#16213c",
                                    fg=COLORS["text"],
                                    insertbackground="#dbe7ff",
                                    relief="flat",
                                    font=("Consolas", self.FS(10)))
        self.power_entry.pack(side="left", padx=(2, 0))
        self._box_set_text(self.power_entry, "power", "150.00")
        self._box_bind_typing(self.power_entry, "power")
        self.power_entry.bind("<FocusOut>",
                              lambda _e: self._power_box_changed())
        self.power_entry.bind("<Return>",
                              lambda _e: self._power_box_changed())
        # At big text the Angle/Power sliders plus Preview, Sound
        # and Pause no longer fit in one row (1051px at text 2.00
        # against a 960px field), so the toggles get their own row
        # below - the same split the main button bar already does.
        tog_row = row
        if self.T > 1.0:
            tog_row = tk.Frame(root, bg="#0b1020")
            tog_row.pack(fill="x")
        self.preview_var = tk.BooleanVar(value=bool(settings["preview"]))
        tk.Checkbutton(tog_row, text="Preview", variable=self.preview_var,
                       bg="#0b1020", fg=COLORS["text"], takefocus=0,
                       selectcolor="#16213c", activebackground="#0b1020",
                       activeforeground=COLORS["text"],
                       font=("Consolas", self.FS(10)),
                       command=self._preview_toggled).pack(side="left",
                                                           padx=(12, 0))
        self.sound_var = tk.BooleanVar(value=bool(settings["sound"]))
        tk.Checkbutton(tog_row, text="Sound", variable=self.sound_var,
                       bg="#0b1020", fg=COLORS["text"], takefocus=0,
                       selectcolor="#16213c", activebackground="#0b1020",
                       activeforeground=COLORS["text"],
                       font=("Consolas", self.FS(10)),
                       command=self._sound_toggled).pack(side="left")
        self.beeper.enabled = self.sound_var.get()
        self.pause_btn = tk.Button(tog_row, text="Pause (H)", command=self.toggle_pause,
                                   bg="#16213c", fg=COLORS["text"], takefocus=0,
                                   activebackground="#22335c", relief="flat",
                                   padx=10, pady=2)
        self.pause_btn.pack(side="right", padx=8)

        # buttons + level pager
        bar = tk.Frame(root, bg="#0b1020")
        bar.pack(fill="x")
        # Big text grows the buttons past the window, so the second
        # half of the bar gets its own row. At 1x text the bar is
        # exactly as before.
        bar2 = None
        if self.T > 1.0:
            bar2 = tk.Frame(root, bg="#0b1020")
            bar2.pack(fill="x")
        self.bar_btns = {}
        for i, (text, cmd) in enumerate(
                (("Launch (Space)", self.space_action),
                 ("Reset (R)", self.reset),
                 ("Undo (U)", self.undo),
                 ("Random", self.new_random_level),
                 ("Editor", self.enter_editor),
                 ("Share level", self.share_level),
                 ("Paste level", self.paste_level_dialog),
                 ("Delete level (+100 orbytes)", self.delete_saved_level),
                 ("My levels", self.my_levels_dialog),
                 ("Clear ghost", self.clear_ghost))):
            parent = bar2 if bar2 is not None and i >= 5 else bar
            btn = tk.Button(parent, text=text, command=cmd, bg="#16213c",
                            fg=COLORS["text"], activebackground="#22335c",
                            relief="flat", padx=10, pady=4, takefocus=0)
            btn.pack(side="left", padx=3, pady=4)
            self.bar_btns[text] = btn
        # Generate ghosts: when off, wins record no ghost and no saved
        # ghost is drawn. Saved ghosts are kept, so turning it back on
        # brings them back.
        self.ghosts_var = tk.BooleanVar(value=bool(settings["ghosts"]))
        tk.Checkbutton(bar2 if bar2 is not None else bar,
                       text="Ghosts", variable=self.ghosts_var,
                       bg="#0b1020", fg=COLORS["text"], takefocus=0,
                       selectcolor="#16213c", activebackground="#0b1020",
                       activeforeground=COLORS["text"],
                       font=("Consolas", self.FS(10)),
                       command=self._ghosts_toggled).pack(side="left",
                                                          padx=(6, 0), pady=4)
        # Window and text scales live in their own row, kept separate:
        # Window resizes the whole fixed layout, Text only grows the
        # fonts. Each has a slider (1.00..2.00) and a box you can
        # type an exact value into. Both boxes take hundredths only
        # (2.12 is fine, 2.123 is not) and clamp above 2.00 - and
        # both stop at the largest size that keeps the window on
        # screen (a bigger value clamps down on release).
        srow = tk.Frame(root, bg="#0b1020")
        srow.pack(fill="x")
        tk.Label(srow, text="Window:", bg="#0b1020", fg=COLORS["dim"],
                 font=("Consolas", self.FS(10))).pack(side="left", padx=(8, 2))
        self.scale_var = tk.DoubleVar(value=self.S)
        self.scale_slider = tk.Scale(
            srow, from_=SCALE_MIN, to=SCALE_MAX, resolution=0.01,
            orient="horizontal", length=int(150 * self.S),
            variable=self.scale_var, command=self._scale_slider_moved,
            bg="#0b1020", fg=COLORS["text"], highlightthickness=0,
            troughcolor="#16213c", takefocus=0, showvalue=False)
        self.scale_slider.pack(side="left")
        self.scale_slider.bind("<ButtonRelease-1>",
                               self._scale_slider_released)
        self.scale_entry = tk.Entry(srow, width=5, bg="#16213c",
                                    fg=COLORS["text"],
                                    insertbackground="#dbe7ff",
                                    relief="flat",
                                    font=("Consolas", self.FS(10)))
        self.scale_entry.pack(side="left", padx=(2, 0))
        self.scale_entry.insert(0, "%.2f" % self.S)
        self.scale_entry.bind("<FocusOut>",
                              lambda _e: self._scale_box_changed())
        self.scale_entry.bind("<Return>",
                              lambda _e: self._scale_box_changed())
        # Typing indicator, same as the aim boxes: a typed value
        # tints white until it is committed. The baseline is
        # seeded here so a freshly built box never tints on its
        # first key (see _box_key_typed).
        self._box_bind_typing(self.scale_entry, "scale")
        self._box_committed["scale"] = "%.2f" % self.S
        tk.Label(srow, text="×", bg="#0b1020", fg=COLORS["dim"],
                 font=("Consolas", self.FS(10))).pack(side="left")
        tk.Label(srow, text="Text:", bg="#0b1020", fg=COLORS["dim"],
                 font=("Consolas", self.FS(10))).pack(side="left",
                                                     padx=(24, 2))
        self.text_var = tk.DoubleVar(value=self.T)
        self.text_slider = tk.Scale(
            srow, from_=SCALE_MIN, to=SCALE_MAX, resolution=0.01,
            orient="horizontal", length=int(150 * self.S),
            variable=self.text_var, command=self._text_slider_moved,
            bg="#0b1020", fg=COLORS["text"], highlightthickness=0,
            troughcolor="#16213c", takefocus=0, showvalue=False)
        self.text_slider.pack(side="left")
        self.text_slider.bind("<ButtonRelease-1>",
                              self._text_slider_released)
        self.text_entry = tk.Entry(srow, width=5, bg="#16213c",
                                   fg=COLORS["text"],
                                   insertbackground="#dbe7ff", relief="flat",
                                   font=("Consolas", self.FS(10)))
        self.text_entry.pack(side="left")
        self.text_entry.insert(0, "%.2f" % self.T)
        self.text_entry.bind("<FocusOut>",
                             lambda _e: self._text_scale_box_changed())
        self.text_entry.bind("<Return>",
                             lambda _e: self._text_scale_box_changed())
        self._box_bind_typing(self.text_entry, "text_scale")
        self._box_committed["text_scale"] = "%.2f" % self.T
        tk.Label(srow, text="×", bg="#0b1020", fg=COLORS["dim"],
                 font=("Consolas", self.FS(10))).pack(side="left")
        self._sync_scale_controls()
        # extra toggles, in their own row: orbit paths and the grid draw
        # on the field, labels hide the planet name tags, effects is
        # particles + starfield twinkle, auto-advance jumps to the next
        # mission after a win, pause-on-unfocus auto-pauses a flight
        # when the window loses focus.
        orow = tk.Frame(root, bg="#0b1020")
        orow.pack(fill="x")
        # At big text the six option toggles plus Rewards no longer
        # fit in one row (1078px at text 2.00 against a 960px
        # field), so the second half gets its own row below.
        orow_b = None
        if self.T > 1.0:
            orow_b = tk.Frame(root, bg="#0b1020")
            orow_b.pack(fill="x")
        self._opt_vars = {}
        for i, (text, key) in enumerate((("Orbit paths", "orbit_paths"),
                          ("Labels", "labels"),
                          ("Effects", "effects"),
                          ("Auto-advance", "auto_advance"),
                          ("Pause on unfocus", "pause_on_unfocus"),
                          ("Grid", "grid"))):
            var = tk.BooleanVar(value=bool(settings[key]))
            self._opt_vars[key] = var
            parent = orow_b if orow_b is not None and i >= 3 else orow
            tk.Checkbutton(parent, text=text, variable=var, bg="#0b1020",
                           fg=COLORS["text"], takefocus=0,
                           selectcolor="#16213c", activebackground="#0b1020",
                           activeforeground=COLORS["text"],
                           font=("Consolas", self.FS(10)),
                           command=lambda k=key: self._opt_toggled(k)
                           ).pack(side="left", padx=(8, 2))
        # Rewards: the orbytes shop (probe colors) and achievements.
        self.rewards_btn = tk.Button(orow, text="Rewards",
                                     command=self.rewards_dialog,
                                     bg="#16213c", fg=COLORS["text"],
                                     takefocus=0,
                                     activebackground="#22335c",
                                     relief="flat", padx=10, pady=2)
        self.rewards_btn.pack(side="right", padx=8)
        # Levels grid, stats page and save backup: at 1x text they
        # ride the options row next to Rewards; at bigger text they
        # get their own row so nothing clips off the edge.
        orow2 = None
        if self.T > 1.0:
            orow2 = tk.Frame(root, bg="#0b1020")
            orow2.pack(fill="x")
        new_btns = (("Levels", self.levels_dialog, "levels_btn"),
                    ("Stats", self.stats_dialog, "stats_btn"),
                    ("Backup save", self.backup_save, "backup_btn"))
        if orow2 is not None:
            for text, cmd, attr in new_btns:
                btn = tk.Button(orow2, text=text, command=cmd,
                                bg="#16213c", fg=COLORS["text"],
                                takefocus=0, activebackground="#22335c",
                                relief="flat", padx=10, pady=2)
                btn.pack(side="left", padx=4, pady=2)
                setattr(self, attr, btn)
        else:
            for text, cmd, attr in reversed(new_btns):
                btn = tk.Button(orow, text=text, command=cmd,
                                bg="#16213c", fg=COLORS["text"],
                                takefocus=0, activebackground="#22335c",
                                relief="flat", padx=10, pady=2)
                btn.pack(side="right", padx=4)
                setattr(self, attr, btn)
        pager = tk.Frame(root, bg="#0b1020")
        pager.pack(fill="x")
        pf = tk.Frame(pager, bg="#0b1020")
        pf.pack()
        self.pager_prev = tk.Button(pf, text="<", width=4, takefocus=0,
                                    command=lambda: self.goto(self.level_i - 1),
                                    bg="#16213c", fg=COLORS["text"],
                                    activebackground="#22335c", relief="flat",
                                    pady=4)
        self.pager_prev.pack(side="left", padx=4, pady=4)
        self.pager_label = tk.Label(pf, text="", width=36, bg="#0b1020",
                                    fg=COLORS["text"],
                                    font=("Consolas", self.FS(11), "bold"))
        self.pager_label.pack(side="left", padx=4)
        self.pager_next = tk.Button(pf, text=">", width=4, takefocus=0,
                                    command=lambda: self.goto(self.level_i + 1),
                                    bg="#16213c", fg=COLORS["text"],
                                    activebackground="#22335c", relief="flat",
                                    pady=4)
        self.pager_next.pack(side="left", padx=4, pady=4)

        # The editor bar is the widest row in the game (951 of 960 px
        # at 1x text): at bigger text the tools no longer fit in one
        # row, so the name/par/burns fields and action buttons move
        # to a second row. At 1x text it is exactly as before.
        self.ed_bar = tk.Frame(root, bg="#0b1020")
        self.ed_bar2 = tk.Frame(root, bg="#0b1020") \
            if self.T > 1.0 else None
        self.ed_tool = tk.StringVar(value="planet")
        self.ed_tool.trace_add("write", self._ed_tool_changed)
        for text, tool in (("Sel", "select"), ("Planet", "planet"),
                           ("Shape", "shape"),
                           ("Pad", "start"),
                           ("Dock", "target"), ("Core", "core"),
                           ("Fuel", "fuel"),
                           ("Wormhole", "wormhole"), ("Orbit", "orbit"),
                           ("Path", "path"), ("Rotate", "rotate"),
                           ("Pulse", "pulse"),
                           ("Barrier", "barrier"),
                           ("Del Bar", "delbarrier"),
                           ("Erase", "erase")):
            tk.Radiobutton(self.ed_bar, text=text, value=tool,
                           variable=self.ed_tool, bg="#0b1020",
                           fg=COLORS["text"], takefocus=0,
                           selectcolor="#22335c", activebackground="#0b1020",
                           activeforeground=COLORS["text"],
                           font=("Consolas", self.FS(10)),
                           indicatoron=False, padx=0, pady=3).pack(side="left", padx=0)
        # second row when the text is big, same row as the tools at 1x
        ed_parent = self.ed_bar2 if self.ed_bar2 is not None \
            else self.ed_bar
        tk.Label(ed_parent, text="Name", bg="#0b1020", fg=COLORS["dim"],
                 font=("Consolas", self.FS(10))).pack(side="left", padx=(4, 2))
        self.ed_name = tk.Entry(ed_parent, width=4, bg="#16213c",
                                fg=COLORS["text"], insertbackground="#dbe7ff",
                                relief="flat", font=("Consolas", self.FS(10)))
        self.ed_name.pack(side="left")
        tk.Label(ed_parent, text="Par", bg="#0b1020", fg=COLORS["dim"],
                 font=("Consolas", self.FS(10))).pack(side="left", padx=(2, 2))
        self.ed_par = tk.Spinbox(ed_parent, from_=1, to=20, width=2,
                                 bg="#16213c", fg=COLORS["text"],
                                 relief="flat", font=("Consolas", self.FS(10)),
                                 command=self._ed_par_changed)
        self.ed_par.pack(side="left")
        self.ed_par.bind(
            "<FocusOut>", lambda _e: self._ed_par_changed())
        self.ed_par.bind(
            "<Return>", lambda _e: self._ed_par_changed())
        tk.Label(ed_parent, text="Burns", bg="#0b1020", fg=COLORS["dim"],
                 font=("Consolas", self.FS(10))).pack(side="left", padx=(2, 2))
        self.ed_burns = tk.Spinbox(ed_parent, from_=2, to=20, width=2,
                                   bg="#16213c", fg=COLORS["text"],
                                   relief="flat", font=("Consolas", self.FS(10)),
                                   command=self._ed_burns_changed)
        self.ed_burns.pack(side="left")
        self.ed_burns.bind(
            "<FocusOut>", lambda _e: self._ed_burns_changed())
        self.ed_burns.bind(
            "<Return>", lambda _e: self._ed_burns_changed())
        for text, cmd in (("Play", self.editor_playtest),
                          ("Save", self.editor_save),
                          ("Clear", self.editor_clear),
                          ("Rename", self.rename_planet),
                          ("Exit", self.exit_editor)):
            btn = tk.Button(ed_parent, text=text, command=cmd,
                            bg="#16213c", fg=COLORS["text"],
                            activebackground="#22335c", relief="flat",
                            padx=1, pady=3, takefocus=0)
            btn.pack(side="left", padx=1)
            if text == "Save":
                self.ed_save_btn = btn
            if text == "Rename":
                self.ed_rename_btn = btn
        self.ed_sub_row = tk.Frame(root, bg="#0b1020")
        tk.Label(self.ed_sub_row, text="Description:", bg="#0b1020",
                 fg=COLORS["dim"],
                 font=("Consolas", self.FS(10))).pack(side="left",
                                                      padx=(2, 4))
        self.ed_sub = tk.Entry(self.ed_sub_row, bg="#16213c",
                               fg=COLORS["text"], width=1,
                               insertbackground="#dbe7ff", relief="flat",
                               font=("Consolas", self.FS(10)))
        self.ed_sub.pack(side="left", fill="x", expand=True, padx=(0, 4))
        # Orbit / path speeds for the selected planet or the armed
        # pad/dock: the wheel does the same thing, but these boxes
        # show the number and let it be typed in.
        tk.Label(self.ed_sub_row, text="Orbit:", bg="#0b1020",
                 fg=COLORS["dim"],
                 font=("Consolas", self.FS(10))).pack(side="left",
                                                      padx=(2, 2))
        self.ed_orbit_spd = tk.Spinbox(
            self.ed_sub_row, from_=-1.5, to=1.5, increment=0.05,
            width=4, bg="#16213c", fg=COLORS["text"], relief="flat",
            font=("Consolas", self.FS(10)),
            command=lambda: self._ed_orbit_spd_changed(arrow=True))
        self.ed_orbit_spd.pack(side="left")
        self.ed_orbit_spd.bind(
            "<FocusOut>", lambda _e: self._ed_orbit_spd_changed())
        self.ed_orbit_spd.bind(
            "<Return>", lambda _e: self._ed_orbit_spd_changed())
        tk.Label(self.ed_sub_row, text="Path:", bg="#0b1020",
                 fg=COLORS["dim"],
                 font=("Consolas", self.FS(10))).pack(side="left",
                                                      padx=(2, 2))
        self.ed_path_spd = tk.Spinbox(
            self.ed_sub_row, from_=5, to=300, increment=5,
            width=4, bg="#16213c", fg=COLORS["text"], relief="flat",
            font=("Consolas", self.FS(10)),
            command=self._ed_path_spd_changed)
        self.ed_path_spd.pack(side="left")
        self.ed_path_spd.bind(
            "<FocusOut>", lambda _e: self._ed_path_spd_changed())
        self.ed_path_spd.bind(
            "<Return>", lambda _e: self._ed_path_spd_changed())
        # Pulse period for the selected pulsed object: 1..30 s, in
        # 0.5 s steps. It edits only the period - "on" and phase
        # stay as they are. No pulsed object selected: greyed out.
        tk.Label(self.ed_sub_row, text="Pulse:", bg="#0b1020",
                 fg=COLORS["dim"],
                 font=("Consolas", self.FS(10))).pack(side="left",
                                                      padx=(2, 2))
        self.ed_pulse = tk.Spinbox(
            self.ed_sub_row, from_=1, to=30, increment=0.5,
            width=4, bg="#16213c", fg=COLORS["text"], relief="flat",
            font=("Consolas", self.FS(10)),
            command=self._ed_pulse_changed)
        self.ed_pulse.pack(side="left")
        self.ed_pulse.bind(
            "<FocusOut>", lambda _e: self._ed_pulse_changed())
        self.ed_pulse.bind(
            "<Return>", lambda _e: self._ed_pulse_changed())
        # Size for the selected pad, dock, core, fuel canister,
        # wormhole or planet: its radius in px (5..100, 2 px
        # steps). It shows the radius of the selected object and
        # lets it be typed in; the wheel does the same thing with
        # the Sel tool. With several items selected it applies to
        # every selected item that has a size. Only barriers (or
        # nothing) selected: greyed out.
        tk.Label(self.ed_sub_row, text="Size:", bg="#0b1020",
                 fg=COLORS["dim"],
                 font=("Consolas", self.FS(10))).pack(side="left",
                                                      padx=(2, 2))
        self.ed_size = tk.Spinbox(
            self.ed_sub_row, from_=5, to=100, increment=2,
            width=3, bg="#16213c", fg=COLORS["text"], relief="flat",
            font=("Consolas", self.FS(10)),
            command=self._ed_size_changed)
        self.ed_size.pack(side="left")
        self.ed_size.bind(
            "<FocusOut>", lambda _e: self._ed_size_changed())
        self.ed_size.bind(
            "<Return>", lambda _e: self._ed_size_changed())
        # Mass for the selected planet or shaped planet: a gravity
        # multiplier (0.1..10.0, 1.0 is normal). It changes how
        # hard the planet pulls - or pushes, for a repulsor -
        # without changing how big it looks. Nothing else has a
        # mass: the box is enabled when at least one planet is in
        # the selection, and applies to every selected planet.
        tk.Label(self.ed_sub_row, text="Mass:", bg="#0b1020",
                 fg=COLORS["dim"],
                 font=("Consolas", self.FS(10))).pack(side="left",
                                                      padx=(2, 2))
        self.ed_mass = tk.Spinbox(
            self.ed_sub_row, from_=MASS_MIN, to=MASS_MAX, increment=0.1,
            width=4, bg="#16213c", fg=COLORS["text"], relief="flat",
            font=("Consolas", self.FS(10)),
            command=self._ed_mass_changed)
        self.ed_mass.pack(side="left")
        self.ed_mass.bind(
            "<FocusOut>", lambda _e: self._ed_mass_changed())
        self.ed_mass.bind(
            "<Return>", lambda _e: self._ed_mass_changed())
        # Rotate degrees for the Rotate tool: 1..180 deg, 15 by
        # default. The click and the wheel both turn by this amount
        # (Shift reverses); the value is a save setting, so it
        # sticks between sessions.
        tk.Label(self.ed_sub_row, text="Deg:", bg="#0b1020",
                 fg=COLORS["dim"],
                 font=("Consolas", self.FS(10))).pack(side="left",
                                                      padx=(2, 2))
        self.ed_rotate_deg = tk.Spinbox(
            self.ed_sub_row, from_=1, to=180, increment=1,
            width=3, bg="#16213c", fg=COLORS["text"], relief="flat",
            font=("Consolas", self.FS(10)),
            command=self._ed_rotate_deg_changed)
        self.ed_rotate_deg.pack(side="left")
        self.ed_rotate_deg.bind(
            "<FocusOut>", lambda _e: self._ed_rotate_deg_changed())
        self.ed_rotate_deg.bind(
            "<Return>", lambda _e: self._ed_rotate_deg_changed())
        # Time: the flight clock for this level (10-120 s, 25 by
        # default) - it lives here, not on the tools row, because
        # that row is already full at 1x text
        tk.Label(self.ed_sub_row, text="Time:", bg="#0b1020",
                 fg=COLORS["dim"],
                 font=("Consolas", self.FS(10))).pack(side="left",
                                                      padx=(2, 2))
        self.ed_time = tk.Spinbox(
            self.ed_sub_row, from_=10, to=120, width=3,
            bg="#16213c", fg=COLORS["text"], relief="flat",
            font=("Consolas", self.FS(10)),
            command=self._ed_time_changed)
        self.ed_time.pack(side="left")
        self.ed_time.bind(
            "<FocusOut>", lambda _e: self._ed_time_changed())
        self.ed_time.bind(
            "<Return>", lambda _e: self._ed_time_changed())
        # The editor help lives behind this button now: the old
        # permanent hint label ate a tall strip of the editor window.
        self.ed_help_btn = tk.Button(
            self.ed_sub_row, text="Help",
            command=self.editor_help_dialog, bg="#16213c",
            fg=COLORS["text"], activebackground="#22335c",
            relief="flat", padx=5, pady=3, takefocus=0,
            font=("Consolas", self.FS(10)))
        self.ed_help_btn.pack(side="right", padx=(0, 4))
        # Probes row: how many probes spawn, how many must dock, and
        # whether they fly one at a time or all at once. It lives on
        # its own row below the Description row, so the window grows
        # taller instead of wider (the editor still fits 960).
        self.ed_probe_row = tk.Frame(root, bg="#0b1020")
        tk.Label(self.ed_probe_row, text="Probes:", bg="#0b1020",
                 fg=COLORS["dim"],
                 font=("Consolas", self.FS(10))).pack(side="left",
                                                      padx=(0, 2))
        self.ed_probes = tk.Spinbox(
            self.ed_probe_row, from_=1, to=STARTS_MAX, width=3,
            bg="#16213c", fg=COLORS["text"], relief="flat",
            font=("Consolas", self.FS(10)),
            command=self._ed_probes_changed)
        self.ed_probes.pack(side="left")
        self.ed_probes.bind(
            "<FocusOut>", lambda _e: self._ed_probes_changed())
        self.ed_probes.bind(
            "<Return>", lambda _e: self._ed_probes_changed())
        tk.Label(self.ed_probe_row, text="Probe par:", bg="#0b1020",
                 fg=COLORS["dim"],
                 font=("Consolas", self.FS(10))).pack(side="left",
                                                      padx=(2, 2))
        self.ed_probe_par = tk.Spinbox(
            self.ed_probe_row, from_=1, to=DOCKS_MAX, width=3,
            bg="#16213c", fg=COLORS["text"], relief="flat",
            font=("Consolas", self.FS(10)),
            command=self._ed_probe_par_changed)
        self.ed_probe_par.pack(side="left")
        self.ed_probe_par.bind(
            "<FocusOut>", lambda _e: self._ed_probe_par_changed())
        self.ed_probe_par.bind(
            "<Return>", lambda _e: self._ed_probe_par_changed())
        tk.Label(self.ed_probe_row, text="Mode:", bg="#0b1020",
                 fg=COLORS["dim"],
                 font=("Consolas", self.FS(10))).pack(side="left",
                                                      padx=(2, 2))
        self.ed_probe_mode = tk.StringVar(value="One at a time")
        self.ed_probe_menu = tk.OptionMenu(
            self.ed_probe_row, self.ed_probe_mode,
            "One at a time", "All at once")
        self.ed_probe_menu.pack(side="left")
        self.ed_probe_menu.config(
            bg="#16213c", fg=COLORS["text"], activebackground="#22335c",
            relief="flat", takefocus=0,
            font=("Consolas", self.FS(10)))
        # The popup menu is a separate widget: without this it
        # renders in Tk's default small font on a light
        # background, unreadable against the dark UI. Styled
        # here at creation (the UI build re-runs on scale
        # changes) so it survives rebuilds.
        self.ed_probe_menu["menu"].config(
            bg="#16213c", fg=COLORS["text"], activebackground="#22335c",
            activeforeground=COLORS["text"],
            font=("Consolas", self.FS(10)))

        # Editor undo/redo buttons: the same functions Ctrl+Z /
        # Ctrl+Y call, so the buttons and the shortcuts can never
        # drift apart. They live in the Probes row, which has room
        # at 1x text - the tools row is already 951 of 960 px.
        for text, cmd in (("Undo (Ctrl+Z)", self.ed_undo),
                          ("Redo (Ctrl+Y)", self.ed_redo)):
            btn = tk.Button(self.ed_probe_row, text=text, command=cmd,
                            bg="#16213c", fg=COLORS["text"],
                            activebackground="#22335c", relief="flat",
                            padx=2, pady=3, takefocus=0)
            btn.pack(side="left", padx=1)
            if text.startswith("Undo"):
                self.ed_undo_btn = btn
            else:
                self.ed_redo_btn = btn

        # Per-core numbering: when a core is selected, this
        # checkbox marks just that core as numbered (it must be
        # collected in order with the other numbered cores; free
        # cores collect any time). It lives in the Probes row -
        # the Description row above it is already full at 1.25x
        # text. Greyed out unless a core is selected; the state
        # is synced from the selection on every editor redraw.
        self.ed_core_num_var = tk.BooleanVar(value=False)
        self.ed_core_num_chk = tk.Checkbutton(
            self.ed_probe_row, text="Numbered",
            variable=self.ed_core_num_var, bg="#0b1020",
            fg=COLORS["text"], takefocus=0,
            selectcolor="#16213c", activebackground="#0b1020",
            activeforeground=COLORS["text"],
            font=("Consolas", self.FS(10)),
            command=self._ed_core_numbered_toggled)
        self.ed_core_num_chk.pack(side="left", padx=(2, 0))

        # Number all / Clear numbers: one tap numbers every core
        # 1..N in list order, the other strips all numbering (and
        # clears core_order on an old level that sets it). Same
        # Probes-row style as the Undo/Redo buttons.
        for text, cmd in (("Number all", self._ed_number_all_cores),
                          ("Clear numbers",
                           self._ed_clear_core_numbers)):
            btn = tk.Button(self.ed_probe_row, text=text, command=cmd,
                            bg="#16213c", fg=COLORS["text"],
                            activebackground="#22335c", relief="flat",
                            padx=2, pady=3, takefocus=0)
            btn.pack(side="left", padx=1)

        # Copy / Paste / Duplicate: the editor clipboard, on a row
        # of its own below the Probes row. The Probes row is already
        # 1198 of 1200 px at window 1.25x / text 1.5x, so three more
        # buttons in it would blow the 1200 px editor width; a row
        # of its own grows the window taller instead of wider (the
        # same reason the Probes row is a row of its own).
        self.ed_clip_row = tk.Frame(root, bg="#0b1020")
        for text, cmd in (("Copy (Ctrl+C)", self._ed_copy),
                          ("Paste (Ctrl+V)", self._ed_paste),
                          ("Duplicate (Ctrl+D)", self._ed_duplicate)):
            btn = tk.Button(self.ed_clip_row, text=text, command=cmd,
                            bg="#16213c", fg=COLORS["text"],
                            activebackground="#22335c", relief="flat",
                            padx=2, pady=3, takefocus=0)
            btn.pack(side="left", padx=1)
            if text.startswith("Copy"):
                self.ed_copy_btn = btn
            elif text.startswith("Paste"):
                self.ed_paste_btn = btn
            else:
                self.ed_duplicate_btn = btn

        # Typing indicator: every numeric editor box tints white
        # while its text differs from the committed value (see
        # _box_key_typed). Bound once here so a new box can't
        # miss it; the Angle/Power boxes bind at creation.
        for _box, _name in (
                (self.ed_par, "par"), (self.ed_burns, "burns"),
                (self.ed_orbit_spd, "orbit"),
                (self.ed_path_spd, "path"), (self.ed_pulse, "pulse"),
                (self.ed_size, "size"), (self.ed_mass, "mass"),
                (self.ed_rotate_deg, "deg"), (self.ed_time, "time"),
                (self.ed_probes, "probes"),
                (self.ed_probe_par, "probe_par")):
            self._box_bind_typing(_box, _name)

        # result overlay (hidden until a run ends)
        self.overlay = tk.Frame(root, bg="#101a30", bd=2, relief="ridge")
        self.ov_kicker = tk.Label(self.overlay, bg="#101a30",
                                  fg=COLORS["dim"],
                                  font=("Consolas", self.FS(10)))
        self.ov_kicker.pack(padx=18, pady=(12, 0))
        self.ov_title = tk.Label(self.overlay, bg="#101a30",
                                 fg=COLORS["text"],
                                 font=("Consolas", self.FS(17), "bold"))
        self.ov_title.pack(padx=18)
        self.ov_stars = tk.Label(self.overlay, bg="#101a30",
                                 fg=COLORS["station"],
                                 font=("Consolas", self.FS(15)))
        self.ov_stars.pack(padx=18)
        self.ov_text = tk.Label(self.overlay, bg="#101a30", fg=COLORS["text"],
                                font=("Consolas", self.FS(10)),
                                wraplength=int(380 * self.S),
                                justify="center")
        self.ov_text.pack(padx=18, pady=(2, 6))
        ov_bar = tk.Frame(self.overlay, bg="#101a30")
        ov_bar.pack(pady=(0, 12))
        self.ov_next = tk.Button(ov_bar, text="Next mission",
                                 command=lambda: self.goto(self.level_i + 1),
                                 bg="#16213c", fg=COLORS["text"], takefocus=0,
                                 activebackground="#22335c", relief="flat",
                                 padx=10, pady=4)
        self.ov_next.pack(side="left", padx=4)
        tk.Button(ov_bar, text="Replay", command=self.reset, bg="#16213c",
                  fg=COLORS["text"], takefocus=0, activebackground="#22335c",
                  relief="flat", padx=10, pady=4).pack(side="left", padx=4)

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<Double-Button-1>", self.on_double_click)
        self.canvas.bind("<Triple-Button-1>", self.on_double_click)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        root.bind("<ButtonRelease-1>", self.on_release_anywhere)
        self._key("<space>", self.space_action)
        self._key("<KeyPress-r>", self.reset)
        self._key("<KeyPress-R>", self.reset)
        self._key("<KeyPress-u>", self.undo)
        self._key("<KeyPress-U>", self.undo)
        self._key("<Control-z>", self.ed_undo)
        self._key("<Control-Z>", self.ed_undo)
        self._key("<Control-y>", self.ed_redo)
        self._key("<Control-Shift-Z>", self.ed_redo)
        # Editor clipboard: copy / paste / duplicate the selection.
        # _key keeps them silent in text fields, so Ctrl+C / Ctrl+V
        # still copy and paste text in the name and description
        # boxes (and Ctrl+D does nothing there, instead of
        # duplicating a planet while the player is typing).
        self._key("<Control-c>", self._ed_copy)
        self._key("<Control-C>", self._ed_copy)
        self._key("<Control-v>", self._ed_paste)
        self._key("<Control-V>", self._ed_paste)
        self._key("<Control-d>", self._ed_duplicate)
        self._key("<Control-D>", self._ed_duplicate)
        self._key("<Delete>", self.ed_delete_selection)
        self._key("<BackSpace>", self.ed_delete_selection)
        self._key("<Escape>", self._ed_escape)
        self._key("<KeyPress-n>", lambda: self.goto(self.level_i + 1))
        self._key("<KeyPress-N>", lambda: self.goto(self.level_i + 1))
        self._key("<KeyPress-p>", lambda: self.goto(self.level_i - 1))
        self._key("<KeyPress-P>", lambda: self.goto(self.level_i - 1))
        self._key("<KeyPress-h>", self.toggle_pause)
        self._key("<KeyPress-H>", self.toggle_pause)
        self._key("<Tab>", self.cycle_probe, break_in_play=True)
        self._key("<Shift-Tab>", lambda: None, break_in_play=True)
        # real Shift-Tab arrives as keysym ISO_Left_Tab, not
        # Tab-with-Shift: without this the key falls through to
        # Tk's default traversal and focus walks into a text box
        # mid-flight, after which Tab stops cycling entirely
        self._key("<ISO_Left_Tab>", lambda: None, break_in_play=True)
        self._key("<Left>", lambda: self.nudge_aim(-2, 0))
        self._key("<Right>", lambda: self.nudge_aim(2, 0))
        self._key("<Up>", lambda: self.nudge_aim(0, 4))
        self._key("<Down>", lambda: self.nudge_aim(0, -4))
        root.bind("<MouseWheel>", self._on_wheel_guarded)
        root.bind("<KeyRelease-Shift_L>", self._on_shift_release)
        root.bind("<KeyRelease-Shift_R>", self._on_shift_release)
        root.bind("<FocusOut>", self._on_focus_out)
        root.bind("<Button-1>", self._click_defocus)
        # Right- and middle-click are clicks on something else
        # too: they drop focus the same way (nothing in the game
        # uses Button-2/3, so there is no behaviour to preserve).
        root.bind("<Button-2>", self._click_defocus)
        root.bind("<Button-3>", self._click_defocus)
        root.focus_set()

        self.level_i = 0
        self._syncing = False
        self._tick_count = 0
        self.load_level(0)
        self._fit_window()
        if not getattr(root, "_orbital_tick", False):
            root._orbital_tick = True
            self.tick()

    # ---------------- scale helpers ----------------
    def FS(self, pts):
        """Text size: window scale times text scale. Every font in the
        game uses this - game text and button/chrome text alike - so
        the Text setting grows all of it. The two bars that already
        fill the window at 1x (the main button bar and the editor
        bar) split into two rows when the text is bigger than 1x,
        so the layout still fits. The size is NEGATIVE: Tk reads a
        negative font size as pixels, not points, so the rendered
        size no longer depends on Tk's scaling factor. That factor
        is supposed to be 1.0 (set in __init__) but Tk re-derives
        it from the display DPI (2.0 at 150% scaling) whenever the
        window moves or the display wakes, which used to blow all
        the text up 2x while the pixel-based canvas stayed the
        same size."""
        return -max(8, int(round(pts * self.S * self.T)))

    def X(self, v):
        return v * self.S

    def PTS(self, flat):
        s = self.S
        return [v * s for v in flat]

    def _fit_window(self):
        """Size the window to exactly hug its contents. Without this,
        a rebuilt UI (scale change) can keep the old window size and
        clip or pad the rows."""
        self.root.update_idletasks()
        self.root.geometry("%dx%d" % (self.root.winfo_reqwidth(),
                                      self.root.winfo_reqheight()))

    # ---------------- scale fit cap ----------------
    # A scale must never make the window bigger than the screen:
    # the effective cap is min(2.00, the largest hundredths value
    # that still fits). The size is always the window's real
    # required size, so bar splits and header wraps are accounted
    # for - and it is measured against the USABLE screen, not the
    # full display: the window's title bar and borders sit on top
    # of the required size, and the taskbar takes the bottom of
    # the screen, so a window that "fits" the raw display still
    # hides its bottom rows behind the taskbar (that is what the
    # 2.00x / 1.97x window in the 1.5.3 video did: required size
    # 2214x2141 against a 3840x2160 display, but the real window
    # is ~2196 tall against a 2088-tall work area). The clamp is
    # enforced by probing: apply the value, measure the real
    # rebuilt window, and step down until it fits. The estimate
    # below is only the jump from the probed size (fixed paddings
    # don't grow with the scale, so it lands a hundredth or two
    # under the true max and the loop finishes it); it is
    # deliberately NOT used to stop the sliders mid-drag, so a
    # drag or a typed value past the max clamps to the true
    # fitting max on release, not to the estimate.

    def _work_area(self):
        """Usable screen rectangle (left, top, right, bottom) in
        the same pixels Tk lays the window out in: the full
        display minus the taskbar. On Windows this comes from the
        system (SPI_GETWORKAREA), which follows the process's DPI
        context exactly like Tk's own screen size does; anywhere
        else it is the whole screen."""
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        if sys.platform.startswith("win"):
            try:
                import ctypes
                rect = (ctypes.c_long * 4)()
                if ctypes.windll.user32.SystemParametersInfoW(
                        48, 0, rect, 0):
                    left, top, right, bottom = (int(v) for v in rect)
                    if right > left and bottom > top:
                        return (left, top, right, bottom)
            except Exception:
                pass
        return (0, 0, sw, sh)

    def _frame_extra(self):
        """Title bar + borders, as (extra width, extra height):
        the real window is bigger than its required (client) size
        by this much, so the fit check must add it. Measured live
        from the window itself on Windows (GetWindowRect against
        the required size); a fixed allowance anywhere else, or
        while the window has never been shown yet."""
        if getattr(self, "_frame_extra_cache", None) is not None:
            return self._frame_extra_cache
        extra = (24, 64)
        if sys.platform.startswith("win") \
                and self.root.winfo_viewable():
            try:
                import ctypes
                rect = (ctypes.c_long * 4)()
                hwnd = self.root.winfo_id()
                if ctypes.windll.user32.GetWindowRect(hwnd, rect):
                    self.root.update_idletasks()
                    dw = int(rect[2] - rect[0]) \
                        - self.root.winfo_reqwidth()
                    dh = int(rect[3] - rect[1]) \
                        - self.root.winfo_reqheight()
                    if 0 <= dw <= 64 and 0 <= dh <= 128:
                        extra = (dw, dh)
                        self._frame_extra_cache = extra
            except Exception:
                pass
        return extra

    def _window_fits(self):
        """True when the laid-out window, title bar and borders
        included, fits inside the usable screen at its current
        position. Only the bottom and right edges are checked
        against the work area (a window the user dragged partly
        off the top or left is their doing, not a scale problem);
        an absurd position (a never-shown or minimised window
        reports huge negative coordinates) counts as (0, 0)."""
        self.root.update_idletasks()
        wa_left, wa_top, wa_right, wa_bottom = self._work_area()
        dw, dh = self._frame_extra()
        x = self.root.winfo_x()
        y = self.root.winfo_y()
        if x < -10000:
            x = 0
        if y < -10000:
            y = 0
        return (x + self.root.winfo_reqwidth() + dw <= wa_right
                and y + self.root.winfo_reqheight() + dh <= wa_bottom)

    def _fit_estimate(self, kind):
        """Largest hundredths scale that should keep the window
        on screen, estimated from the current laid-out size.
        kind is "scale" (window) or "text_scale". For the window
        scale everything grows with it (field and fonts), so the
        size scales about linearly with it. For the text scale
        the field (960x600 times the window scale) stays put and
        only the bars grow, so split the height into the fixed
        field part and the growing bar part; the width is the
        field unless the bars outgrow it, so bound it by the
        same proportional rule as the window scale. The bounds
        are the usable screen minus the window frame, matching
        _window_fits."""
        self.root.update_idletasks()
        w = self.root.winfo_reqwidth()
        h = self.root.winfo_reqheight()
        wa_left, wa_top, wa_right, wa_bottom = self._work_area()
        dw, dh = self._frame_extra()
        sw = wa_right - wa_left - dw
        sh = wa_bottom - wa_top - dh
        if w <= 0 or h <= 0 or sw <= 0 or sh <= 0:
            return SCALE_MAX
        if kind == "scale":
            est = self.S * min(sw / w, sh / h)
        else:
            field_h = HEIGHT * self.S
            bars_h = h - field_h
            if bars_h <= 0:
                est_h = SCALE_MAX
            else:
                est_h = self.T * (sh - field_h) / bars_h
            est_w = self.T * sw / w
            est = min(est_h, est_w)
        est = math.floor(est * 100 + 1e-9) / 100
        return max(SCALE_MIN, min(SCALE_MAX, est))

    def _shrink_to_fit(self, kind, value):
        """A scale was just applied and the UI rebuilt; if the
        window now overflows the usable screen, step the scale
        down to the largest hundredths value that fits (binary
        search over the hundredths - see _shrink_to_fit_inner).
        Each probe step is written to the save BEFORE the
        rebuild: _rebuild_ui re-runs __init__, which reloads the
        save from disk, so an in-memory-only change would be
        silently undone by the very rebuild meant to measure it
        (that is how the 1.5.3 cap ended up clamping nothing - the
        loop spun 60 times and the scale never moved). The probing
        rebuilds stay hidden throughout (see _rebuild_ui) -
        without that, every step flashes a half-built window."""
        hid = self._begin_hidden_rebuild()
        try:
            return self._shrink_to_fit_inner(kind, value)
        finally:
            self._end_hidden_rebuild(hid)

    def _apply_probe_scale(self, kind, value):
        """Store a candidate scale and rebuild to measure it. The
        rebuild is a fit probe (see _rebuild_ui): it skips the
        canvas drawing, so it costs ~30% less than a full one -
        the field items do not change the required size, the
        canvas has a fixed configured size. The caller finishes
        with a full rebuild at the chosen scale, so the game is
        never left undrawn."""
        self.save["settings"][kind] = value
        self.store_save()
        self._rebuild_ui(probe=True)

    def _shrink_to_fit_inner(self, kind, value):
        """Step the scale down to the largest hundredths value
        that fits. One estimate probe first (it usually lands
        just below the max), then a binary search over the
        hundredths: the required size only grows with the scale
        (the field, the fonts and the wrapped labels all grow
        or stay), so the bracket stays valid and the search
        lands on the exact same max the old 0.01-at-a-time walk
        found, in log2 steps instead of one rebuild per hundredth
        (the old walk took 13 rebuilds to find 1.47 from an
        estimate of 1.38; this takes 9). A probe that does not
        fit is not wasted - it narrows the bracket from above -
        so even when the estimate overshoots several times over
        (editor mode: 1.26, 1.14, 1.10... against a true max of
        1.07) the search still finishes in at most 11 rebuilds.
        Each probe is a draw-skipped rebuild, and the search
        ends with one full rebuild at the chosen scale so the
        game is drawn. If even the minimum scale does not fit
        (a very small screen), the minimum is taken anyway and
        the same final rebuild runs - the old early returns
        skipped it, leaving the canvas undrawn and the next
        tick crashing."""
        target = value
        if self._window_fits():
            self.store_save()
            return value
        lo = None
        hi = target
        nxt = self._fit_estimate(kind)
        if nxt >= value:
            nxt = round(value - 0.01, 2)
        nxt = max(SCALE_MIN, nxt)
        self._apply_probe_scale(kind, nxt)
        if self._window_fits():
            lo = nxt
        else:
            hi = nxt
        if lo is None:
            if hi <= SCALE_MIN:
                # The first probe was already at the minimum and it
                # does not fit: take the minimum anyway.
                lo = SCALE_MIN
                hi = SCALE_MIN
            else:
                self._apply_probe_scale(kind, SCALE_MIN)
                if self._window_fits():
                    lo = SCALE_MIN
                else:
                    # Even the minimum scale does not fit (tiny
                    # screen): take it anyway - nothing larger can
                    # fit either - and skip the search below, which
                    # would only re-prove that. Either way the
                    # common tail runs the final full rebuild, so
                    # the game is never left in probe state.
                    lo = SCALE_MIN
                    hi = SCALE_MIN
        lo_c = int(round(lo * 100))
        hi_c = int(round(hi * 100))
        while hi_c - lo_c > 1:
            mid_c = (lo_c + hi_c) // 2
            self._apply_probe_scale(kind, mid_c / 100.0)
            if self._window_fits():
                lo_c = mid_c
            else:
                hi_c = mid_c
        value = lo_c / 100.0
        self.save["settings"][kind] = value
        self.store_save()
        self._rebuild_ui()
        return value

    def _clamp_scales_to_screen(self):
        """Startup guard: a save written when the cap was higher
        (or on a bigger screen than this one) can leave the
        window overflowing. Shrink the window scale first, then
        the text scale, until the window fits."""
        if self._window_fits():
            return
        for kind in ("scale", "text_scale"):
            if self._window_fits():
                return
            cur = self.S if kind == "scale" else self.T
            fit = self._fit_estimate(kind)
            if fit < cur:
                if kind == "scale":
                    self.apply_scale(fit)
                else:
                    self.apply_text_scale(fit)

    def _sync_scale_controls(self):
        """Show the current scales in the slider and the typeable
        boxes (called after the UI is built). A box the user is
        typing in is left alone."""
        if hasattr(self, "scale_slider"):
            self.scale_slider.set(self.S)
        if hasattr(self, "text_slider"):
            self.text_slider.set(self.T)
        if hasattr(self, "scale_entry") \
                and self.root.focus_get() is not self.scale_entry:
            self._box_set_text(self.scale_entry, "scale",
                               "%.2f" % self.S)
        if hasattr(self, "text_entry") \
                and self.root.focus_get() is not self.text_entry:
            self._box_set_text(self.text_entry, "text_scale",
                               "%.2f" % self.T)

    def _scale_slider_moved(self, value):
        """Dragging the window-scale slider: show the value in
        the typeable box live; the new scale only applies when
        the drag is released (rebuilding the whole UI on every
        tick would destroy the slider mid-drag). Releasing past
        the fitting max applies the fitting max instead."""
        if self.root.focus_get() is self.scale_entry:
            return   # don't fight the user's typing
        try:
            v = round(float(value), 2)
        except (TypeError, ValueError):
            return
        self._box_set_text(self.scale_entry, "scale", "%.2f" % v)

    def _scale_slider_released(self, _event=None):
        """The window-scale slider was let go: apply the value
        it shows (the box was kept in step while dragging)."""
        self._scale_box_changed()

    def _text_slider_moved(self, value):
        """Dragging the text-scale slider: show the value in
        the typeable box live; the new scale only applies when
        the drag is released (rebuilding the whole UI on every
        tick would destroy the slider mid-drag). Releasing past
        the fitting max applies the fitting max instead."""
        if self.root.focus_get() is self.text_entry:
            return   # don't fight the user's typing
        try:
            v = round(float(value), 2)
        except (TypeError, ValueError):
            return
        self._box_set_text(self.text_entry, "text_scale", "%.2f" % v)

    def _text_slider_released(self, _event=None):
        """The text-scale slider was let go: apply the value
        it shows (the box was kept in step while dragging)."""
        self._text_scale_box_changed()

    def _scale_box_changed(self):
        """Commit the typed window scale: hundredths only, 1.00
        to 2.00 (above clamps to 2.00, and to the largest size
        that still fits on screen); bad text resets the box
        to the current scale, like the Size box."""
        v = _parse_scale_text(self.scale_entry.get())
        if v is None:
            self._box_set_text(self.scale_entry, "scale",
                               "%.2f" % self.S)
            return
        new = _valid_scale(v, self.S)
        if new == self.S:
            self._box_set_text(self.scale_entry, "scale",
                               "%.2f" % self.S)
            return
        self.apply_scale(new)

    def _text_scale_box_changed(self):
        """Commit the typed text scale: same rules as the window
        box (hundredths only, 1.00 to 2.00, above clamps to the
        largest size that still fits on screen)."""
        v = _parse_scale_text(self.text_entry.get())
        if v is None:
            self._box_set_text(self.text_entry, "text_scale",
                               "%.2f" % self.T)
            return
        new = _valid_scale(v, self.T)
        if new == self.T:
            self._box_set_text(self.text_entry, "text_scale",
                               "%.2f" % self.T)
            return
        self.apply_text_scale(new)

    def _begin_hidden_rebuild(self):
        """Hide the window for a rebuild (returns whether this
        call hid it). Nested: a counter on the root - which
        survives the __init__ a rebuild runs - keeps the window
        hidden until the outermost rebuild finishes, so the
        fit-cap probe loop does not flash once per step. A window
        that is already hidden is left alone."""
        depth = getattr(self.root, "_orbital_rebuild_depth", 0)
        hid = False
        if depth == 0 and self.root.winfo_viewable():
            self.root.withdraw()
            hid = True
        self.root._orbital_rebuild_depth = depth + 1
        return hid

    def _end_hidden_rebuild(self, hid):
        """Undo _begin_hidden_rebuild: show the window again
        only when the outermost rebuild is done."""
        depth = getattr(self.root, "_orbital_rebuild_depth", 1) - 1
        self.root._orbital_rebuild_depth = depth
        if depth == 0 and hid:
            self.root.deiconify()
            self.root.update_idletasks()
            # The withdraw/deiconify round-trip drops the focus,
            # and a rebuild's mass widget destroy leaves it a Tk
            # event-ordering race anyway (nowhere, or the window,
            # run to run) - with focus nowhere, hotkeys stop
            # working until the player clicks again. In pure play
            # the window itself takes focus back after a rebuild:
            # a rebuild is always triggered by a scale/text-scale
            # change, i.e. a defocus commit, so the window is the
            # right focus afterwards. Editor and playtest rebuilds
            # focus the canvas in _rebuild_ui_inner and are left
            # alone. This uses focus_force, not focus_set: after
            # the withdraw the app no longer owns the input focus,
            # and a plain focus_set on the toplevel is then a
            # no-op (verified under Xvfb - focus stays None). It
            # only ever fires while focus is nowhere, so it cannot
            # steal focus from another app: alt-tabbing away
            # leaves Tk's focus set, never None. The restore runs
            # twice on purpose: once now, and once 100 ms later -
            # the X FocusOut from the withdraw is delivered late
            # and can clear the first one after the event queue
            # has already gone idle (an after_idle re-check fires
            # too early, while focus is still the window). The
            # delayed check only acts while focus is still
            # nowhere, so it never steals focus the player has
            # since placed in a text box.
            if getattr(self, "mode", "play") == "play" and \
                    getattr(self, "editor", None) is None:
                def _refocus():
                    try:
                        if not self.root.winfo_exists():
                            return
                        if getattr(self, "mode", "play") != "play" or \
                                getattr(self, "editor", None) is not None:
                            return
                        if self.root.focus_get() is None:
                            self.root.focus_force()
                    except tk.TclError:
                        pass
                try:
                    self.root.focus_force()
                except tk.TclError:
                    pass
                try:
                    self.root.after(100, _refocus)
                except tk.TclError:
                    pass

    def _rebuild_ui(self, probe=False):
        """Rebuild the whole layout at the current scales (window
        stays locked; nothing shifts mid-game). Keeps the open level
        and any editor work in progress. The window is hidden for
        the rebuild: destroying every widget and resizing the
        window while it is visible lets the window manager show
        half-built frames - a translucent ghost of the old size
        over the new one, blank white buttons, even a frame with
        the window gone entirely (the 1.5.3 video showed all
        three, including the header drawn twice at two sizes, the
        old large render overlapping the new small one).
        probe=True marks this rebuild as a fit probe: the canvas
        drawing is skipped (see draw_static / _create_dyn_items),
        which makes it ~30% cheaper, because a probe only
        measures the laid-out size. A normal rebuild always
        draws; the flag is cleared here so a probe can never
        leak into the live UI."""
        if probe:
            self._probe_no_draw = True
        else:
            self._probe_no_draw = False
        hid = self._begin_hidden_rebuild()
        try:
            self._rebuild_ui_inner()
        finally:
            self._end_hidden_rebuild(hid)
            self._probe_no_draw = False

    def _rebuild_ui_inner(self):
        """The rebuild itself (see _rebuild_ui for the hiding)."""
        if getattr(self, "editor", None) is not None \
                and hasattr(self, "ed_par"):
            # Commit any typed-but-uncommitted box values first,
            # while the old boxes and selection still exist: the
            # scale controls are takefocus=0, so no FocusOut fires
            # before a rebuild, and ed_keep below only carries the
            # level boxes' raw text - a typed Size/Mass/Deg was
            # silently dropped, and garbage typed into a level
            # box became its committed baseline on restore. The
            # commit is the canvas-press one (clamping, write-back,
            # garbage resets to the committed value), except the
            # undo/redo stacks are put back exactly as they were:
            # a rebuild is a view change and pushes no undo step.
            _undo_keep = list(self._ed_undo)
            _redo_keep = list(self._ed_redo)
            self._ed_commit_all_boxes()
            self._ed_undo[:] = _undo_keep
            self._ed_redo[:] = _redo_keep
        keep = self.level_i
        mode_keep = self.mode
        sess_keep = list(self.session_levels)
        pt_keep = self._playtest_pos
        aim_keep = None
        if mode_keep == "play" and getattr(self, "probes", None):
            # Stash the launch aim (per probe): the rebuild below
            # re-runs __init__ + load_level(), which resets the aim
            # to the 0.00/150.00 defaults. The active probe's aim
            # lives in the view until a Tab writes it back, so
            # take it from the view, the rest from the records.
            # Only a same-level rebuild reaches here (a level
            # switch calls load_level directly), so the stashed
            # aim can never leak into another level.
            aim_keep = ([(pr["has_aim"], pr["angle_deg"], pr["power"])
                         for pr in self.probes],
                        getattr(self, "active", 0))
            aim_keep[0][aim_keep[1]] = (self.has_aim, self.angle_deg,
                                        self.power)
        ed_keep = None
        if self.editor is not None:
            ed_keep = (self.editor, self.ed_name.get(), self.ed_par.get(),
                       self.ed_burns.get(), self.ed_tool.get(),
                       self.ed_sub.get(), self.ed_time.get(),
                       self.ed_probes.get(), self.ed_probe_par.get(),
                       self.ed_probe_mode.get(),
                       self._ed_undo, self._ed_redo, self._ed_clipboard)
        for w in self.root.winfo_children():
            w.destroy()
        self.__init__(self.root)
        self.session_levels = sess_keep
        self._playtest_pos = pt_keep
        total = len(self.all_levels())
        self.load_level(min(keep, total - 1))
        if aim_keep is not None:
            # Same level, same pads (the pad draw is seeded by the
            # level index), so the stashed per-probe aims slot back
            # in by index and the view follows the active probe.
            for pr, (ha, ad, pw) in zip(self.probes, aim_keep[0]):
                pr["has_aim"], pr["angle_deg"], pr["power"] = ha, ad, pw
            if aim_keep[1] < len(self.probes):
                self.active = aim_keep[1]
            self._write_view()
            # the facing is per-probe and load_level reset it to
            # 0.0: recompute it from the restored aim now, so the
            # stored facing is true before the next tick redraws
            self._update_probe_facing()
            self._sync_sliders()
        if ed_keep is not None:
            # Back into the editor with the work in progress intact -
            # a scale change must never silently throw it away.
            self.editor = ed_keep[0]
            if mode_keep == "editor":
                self.enter_editor()
            else:
                # Playtesting: the editor dict survives so Playtest
                # -> Editor returns to the same work, but the
                # rebuild must not yank the player out of the
                # playtest - the mode stays "play" and the editor
                # bars stay packed-forgot. Only the entry values,
                # the tool and the undo stacks are restored below.
                # The canvas keeps the focus it had for aiming.
                self.canvas.focus_set()
            self.ed_name.delete(0, "end")
            self.ed_name.insert(0, ed_keep[1])
            self._box_set_text(self.ed_par, "par", ed_keep[2])
            self._box_set_text(self.ed_burns, "burns", ed_keep[3])
            # The ed_tool write-trace fires on every set, even one
            # that restores the same tool - and _ed_tool_changed
            # drops half-drawn work on a real tool switch (a
            # same-value write is a no-op for the clears). Guard
            # the restore so a scale change mid-draw keeps the work
            # in progress. The try/finally keeps the guard from
            # ever leaking, even if the set raises.
            self._ed_restoring_tool = True
            try:
                self.ed_tool.set(ed_keep[4])
            finally:
                self._ed_restoring_tool = False
            self.ed_sub.delete(0, "end")
            self.ed_sub.insert(0, ed_keep[5])
            self._box_set_text(self.ed_time, "time", ed_keep[6])
            self._box_set_text(self.ed_probes, "probes", ed_keep[7])
            self._box_set_text(self.ed_probe_par, "probe_par",
                               ed_keep[8])
            self.ed_probe_mode.set(ed_keep[9])
            # The undo/redo stacks too: __init__ re-runs above and
            # resets them to empty, so a scale change mid-edit used
            # to silently throw the whole Ctrl+Z history away.
            self._ed_undo = ed_keep[10]
            self._ed_redo = ed_keep[11]
            # The clipboard too: __init__ re-runs above and resets
            # it to None, so a scale change mid-edit used to
            # silently throw the copy away.
            self._ed_clipboard = ed_keep[12]
            if mode_keep == "editor" \
                    and not getattr(self, "_probe_no_draw", False):
                # Sync the toolbar buttons right away. They are
                # created with Tk's default state/text and the only
                # other sync is draw_editor() on the next tick, so
                # without this they read stale for one frame after
                # a rebuild (Undo/Redo/Rename enabled with empty
                # stacks and no selection, Save without its price
                # label on a new level). Skipped on probe rebuilds:
                # draw_editor() redraws the editor canvas, and a
                # probe must not draw anything - the final full
                # rebuild is where the sync happens. Also skipped
                # while playtesting: draw_editor() wipes the canvas
                # and redraws it as the editor, which would throw
                # the playtest level away.
                self.draw_editor()
        self._fit_window()

    def _any_probe_flying(self):
        """True when any probe record is mid-flight: in sim mode
        the view state is "aim" while another probe flies, so the
        view state alone cannot tell a scale change whether a
        flight is live - a rebuild would load the level again and
        throw the attempt away. Play mode only: in the editor the
        probe records are not a live flight."""
        if self.mode != "play":
            return False
        return any(pr.get("state") == "fly"
                   for pr in getattr(self, "probes", None) or [])

    def apply_scale(self, scale):
        """Change the window scale: the layout is rebuilt at the new
        size. Any value from 1.00 to 2.00 in hundredths is allowed
        (the slider and the typeable box both feed in here), but
        the scale stops at the largest size that keeps the window
        on screen - a bigger value clamps down to the fitting max."""
        scale = _valid_scale(scale, self.S)
        if scale == self.S:
            return
        if self.state == "fly" or self._any_probe_flying():
            # A flight is live (possibly paused): rebuilding the UI
            # would load the level again and throw the attempt away,
            # so refuse and keep the flight. The scale applies once
            # the flight is finished or reset. The controls are put
            # back to the scale that actually stuck.
            self.message = "Finish or reset the flight first."
            self._sync_scale_controls()
            if hasattr(self, "scale_entry"):
                self._box_set_text(self.scale_entry, "scale",
                                   "%.2f" % self.S)
            if hasattr(self, "text_entry"):
                self._box_set_text(self.text_entry, "text_scale",
                                   "%.2f" % self.T)
            self.sync_ui()
            return
        self.save["settings"]["scale"] = scale
        self.store_save()
        hid = self._begin_hidden_rebuild()
        try:
            self._rebuild_ui()
            self._shrink_to_fit("scale", scale)
        finally:
            self._end_hidden_rebuild(hid)

    def apply_text_scale(self, text_scale):
        """Change the text scale: every font in the game grows
        (HUD, mission text, canvas labels, buttons and checkboxes),
        the field and the window stay the same size. The two bars
        that already fill the window at 1x split into two rows when
        the text is bigger than 1x, so the layout still fits. Same
        rebuild as a window-scale change, since every font size
        comes from FS(). Any value from 1.00 to 2.00 in hundredths
        is allowed (the typeable box and the slider feed in here),
        but the scale stops at the largest size that keeps the
        window on screen - a bigger value clamps down to the
        fitting max."""
        text_scale = _valid_scale(text_scale, self.T)
        if text_scale == self.T:
            return
        if self.state == "fly" or self._any_probe_flying():
            # Same refusal as a window-scale change mid-flight:
            # rebuilding would throw the live attempt away.
            self.message = "Finish or reset the flight first."
            self._sync_scale_controls()
            if hasattr(self, "scale_entry"):
                self._box_set_text(self.scale_entry, "scale",
                                   "%.2f" % self.S)
            if hasattr(self, "text_entry"):
                self._box_set_text(self.text_entry, "text_scale",
                                   "%.2f" % self.T)
            self.sync_ui()
            return
        self.save["settings"]["text_scale"] = text_scale
        self.store_save()
        hid = self._begin_hidden_rebuild()
        try:
            self._rebuild_ui()
            self._shrink_to_fit("text_scale", text_scale)
        finally:
            self._end_hidden_rebuild(hid)

    # ---------------- save / progress ----------------
    def load_save(self):
        fresh = {"unlocked": 0, "stars": {}, "cores": {}, "flybys": {},
                 "ghost": {}, "custom": [], "recent_codes": [],
                 "campaign_len": len(LEVELS), "times": {},
                 "orbytes": 0, "colors": [],
                 "probe_color": COLORS["probe"], "achievements": {},
                 "trail_colors": [], "trail_color": COLORS["probe"],
                 "particle_colors": [],
                 "particle_color": COLORS["probe"],
                 "probe_shapes": [], "probe_shape": "Circle",
                 "stats": {k: 0 for k in STAT_KEYS},
                 "settings": {"sound": True, "preview": True,
                              "ghosts": True, "scale": 1.0,
                              "text_scale": 1.0, "orbit_paths": True,
                              "labels": True, "effects": True,
                              "auto_advance": False,
                              "pause_on_unfocus": True, "grid": False,
                              "rotate_deg": 15},
                 "v": 4}
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as fh:
                data = json.load(fh)
        except Exception:
            return fresh
        if not isinstance(data, dict):
            return fresh
        try:
            if data.get("v") not in (2, 3, 4):
                data["stars"] = {}   # missions changed in v2; unlocks only
            out = dict(fresh)
            try:
                out["unlocked"] = max(0, min(int(data.get("unlocked", 0)),
                                             len(LEVELS) - 1))
            except (TypeError, ValueError, OverflowError):
                out["unlocked"] = 0
            out["stars"] = _record_ints(data.get("stars", {}), 0, 3)
            if data.get("v") in (3, 4):
                out["cores"] = _record_ints(data.get("cores", {}), 0, None)
            if data.get("v") == 4:
                out["flybys"] = _record_ints(data.get("flybys", {}), 0, None)
                times = {}
                _raw_times = data.get("times", {})
                if not isinstance(_raw_times, dict):
                    _raw_times = {}
                for k, v in _raw_times.items():
                    try:
                        fv = float(v)
                    except (TypeError, ValueError):
                        continue
                    if math.isfinite(fv) and fv >= 0:
                        times[str(k)] = round(fv, 2)
                out["times"] = times
                # Ghost entries are drawn from directly, so keep only
                # well-formed ones: a dict whose segments are lists of
                # [x, y] number pairs. Old saves stored one flat "pts"
                # list; those migrate to a single segment. Anything else
                # is dropped, not crashed on.
                ghosts = {}
                _raw_ghost = data.get("ghost", {})
                if not isinstance(_raw_ghost, dict):
                    _raw_ghost = {}
                for key, gh in _raw_ghost.items():
                    if not isinstance(gh, dict):
                        continue
                    segs = gh.get("segs")
                    if not isinstance(segs, list):
                        pts = gh.get("pts")
                        segs = [pts] if isinstance(pts, list) else None
                    if not segs:
                        continue
                    clean_segs = []
                    for seg in segs:
                        if not isinstance(seg, list) or len(seg) < 2:
                            continue
                        clean = []
                        bad = False
                        for q in seg:
                            if not isinstance(q, (list, tuple)) \
                                    or len(q) != 2 \
                                    or not all(isinstance(v, (int, float))
                                               for v in q):
                                bad = True
                                break
                            clean.append([q[0], q[1]])
                        if not bad:
                            clean_segs.append(clean)
                    if not clean_segs:
                        continue
                    try:
                        ghosts[str(key)] = {
                            "segs": clean_segs,
                            "burns": int(gh.get("burns", 99)),
                            "stars": int(gh.get("stars", 0))}
                    except Exception:
                        continue
                out["ghost"] = ghosts
                custom = []
                _raw_custom = data.get("custom", [])
                if not isinstance(_raw_custom, list):
                    _raw_custom = []
                for lv in _raw_custom:
                    clean = _sanitize_custom_level(lv)
                    if clean is not None:
                        custom.append(clean)
                out["custom"] = custom
                # Campaign growth shifts custom records: records are
                # keyed by global index and customs sit after the
                # campaign, so when a version adds missions the old
                # custom keys point at new campaign missions
                # instead. The save now stamps the campaign length
                # it was written with, so shift every key at or past
                # it by the growth. Saves written before the stamp
                # carry no length and cannot be remapped - they keep
                # the old keys.
                try:
                    old_len = int(data.get("campaign_len", 0))
                except (TypeError, ValueError, OverflowError):
                    old_len = 0
                if 0 < old_len < len(LEVELS):
                    delta = len(LEVELS) - old_len
                    for field in ("stars", "cores", "flybys", "ghost",
                                  "times"):
                        shifted = {}
                        for k, v in out[field].items():
                            try:
                                ki = int(k)
                            except (TypeError, ValueError):
                                continue
                            if ki >= old_len:
                                ki += delta
                            shifted[str(ki)] = v
                        out[field] = shifted
                out["campaign_len"] = len(LEVELS)
                # Recently pasted / imported level codes, newest first.
                # Duplicates are meaningless here, so they are dropped
                # first-seen, like the probe shapes below.
                _raw_codes = data.get("recent_codes", [])
                if not isinstance(_raw_codes, list):
                    _raw_codes = []
                out["recent_codes"] = []
                for c in _raw_codes:
                    if isinstance(c, str) \
                            and c.startswith(LEVEL_CODE_PREFIX) \
                            and c not in out["recent_codes"]:
                        out["recent_codes"].append(c)
                out["recent_codes"] = out["recent_codes"][:8]
                # Records keyed past the last persistent level are
                # leftovers from session levels (Random / playtest):
                # they share the index space but vanish when the game
                # closes, so a later custom level at that index would
                # inherit a Random run's stars, cores or ghost. Drop
                # them, and clamp surviving core bests to what the
                # level actually has, so "5/0 cores" can never show.
                last = len(LEVELS) + len(out["custom"])
                levels = LEVELS + out["custom"]
                for field in ("stars", "cores", "flybys", "ghost",
                              "times"):
                    kept = {}
                    for k, v in out[field].items():
                        try:
                            ki = int(k)
                        except (TypeError, ValueError):
                            continue
                        if 0 <= ki < last:
                            kept[k] = v
                    out[field] = kept
                for k, v in list(out["cores"].items()):
                    try:
                        total = len(levels[int(k)].get("cores", []))
                        if int(v) > total:
                            out["cores"][k] = total
                    except (TypeError, ValueError, IndexError):
                        continue
                # Orbytes, probe colors and achievements: earned and
                # bought in play, so keep only well-formed values.
                # Duplicates are meaningless in the owned-color
                # lists, so they are dropped first-seen, like the
                # probe shapes below.
                try:
                    out["orbytes"] = max(0, int(data.get("orbytes", 0)))
                except (TypeError, ValueError, OverflowError):
                    out["orbytes"] = 0
                out["colors"] = []
                for c in _guard_list(data.get("colors", [])):
                    if isinstance(c, str) and c in PROBE_COLOR_HEX \
                            and c not in out["colors"]:
                        out["colors"].append(c)
                out["trail_colors"] = []
                for c in _guard_list(data.get("trail_colors", [])):
                    if isinstance(c, str) and c in PROBE_COLOR_HEX \
                            and c not in out["trail_colors"]:
                        out["trail_colors"].append(c)
                out["particle_colors"] = []
                for c in _guard_list(data.get("particle_colors", [])):
                    if isinstance(c, str) and c in PROBE_COLOR_HEX \
                            and c not in out["particle_colors"]:
                        out["particle_colors"].append(c)
                # An equipped color must be owned (or the free
                # default gold), the same rule the probe shape
                # below already had: a hand-edited save naming a
                # valid shop hex with an empty owned list reads
                # as the default, not as a free equip.
                def _equipped(raw, owned_names):
                    col = str(raw)
                    if col == COLORS["probe"] or col in {
                            PROBE_COLOR_HEX[n] for n in owned_names}:
                        return col
                    return COLORS["probe"]
                out["probe_color"] = _equipped(
                    data.get("probe_color", COLORS["probe"]),
                    out["colors"])
                out["trail_color"] = _equipped(
                    data.get("trail_color", COLORS["probe"]),
                    out["trail_colors"])
                out["particle_color"] = _equipped(
                    data.get("particle_color", COLORS["probe"]),
                    out["particle_colors"])
                # Probe shapes: bought shapes are a list of valid
                # names (Circle is free and never listed); the
                # current shape must be owned, or it reads as
                # Circle.
                out["probe_shapes"] = []
                for s in _guard_list(data.get("probe_shapes", [])):
                    if isinstance(s, str) and s in PROBE_SHAPES \
                            and s != "Circle" \
                            and s not in out["probe_shapes"]:
                        out["probe_shapes"].append(s)
                ps = str(data.get("probe_shape", "Circle"))
                out["probe_shape"] = ps \
                    if ps in PROBE_SHAPES \
                    and (ps == "Circle"
                         or ps in out["probe_shapes"]) \
                    else "Circle"
                _raw_ach = data.get("achievements", {})
                if not isinstance(_raw_ach, dict):
                    _raw_ach = {}
                out["achievements"] = {
                    k: True
                    for k, v in _raw_ach.items()
                    if k in ACHIEVEMENT_TITLES and v}
                # Lifetime stats: keep only known keys with int
                # values >= 0; anything else (or a missing key) is 0.
                stats = {}
                raw_stats = data.get("stats", {})
                if not isinstance(raw_stats, dict):
                    raw_stats = {}
                for k in STAT_KEYS:
                    try:
                        stats[k] = max(0, int(raw_stats.get(k, 0)))
                    except (TypeError, ValueError, OverflowError):
                        stats[k] = 0
                out["stats"] = stats
                st = data.get("settings", {})
                if not isinstance(st, dict):
                    st = {}
                out["settings"] = {
                    "sound": _setting_bool(st.get("sound", True)),
                    "preview": _setting_bool(st.get("preview", True)),
                    "ghosts": _setting_bool(st.get("ghosts", True)),
                    "scale": _valid_scale(st.get("scale", 1.0)),
                    "text_scale": _valid_scale(
                        st.get("text_scale", 1.0)),
                    "orbit_paths": _setting_bool(
                        st.get("orbit_paths", True)),
                    "labels": _setting_bool(st.get("labels", True)),
                    "effects": _setting_bool(st.get("effects", True)),
                    "auto_advance": _setting_bool(
                        st.get("auto_advance", False)),
                    "pause_on_unfocus": _setting_bool(
                        st.get("pause_on_unfocus", True)),
                    "grid": _setting_bool(st.get("grid", False)),
                    "rotate_deg": 15}
                try:
                    rd = int(float(st.get("rotate_deg", 15)))
                except (TypeError, ValueError, OverflowError):
                    rd = 15
                out["settings"]["rotate_deg"] = rd \
                    if 1 <= rd <= 180 else 15
            return out
        except Exception:
            # Last resort for a save whose structure is broken in a
            # way no per-field guard covers: starting fresh beats
            # crashing on the title screen. A wrong-typed single
            # field never reaches here - each field above has its
            # own guard and drops to its default instead.
            return fresh

    def store_save(self):
        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as fh:
                json.dump(self.save, fh)
        except Exception:
            pass

    def all_levels(self):
        return LEVELS + self.save["custom"] + self.session_levels

    def is_campaign(self, idx=None):
        return (self.level_i if idx is None else idx) < len(LEVELS)

    def record_cores(self):
        """Track the best core haul for this mission, from completed
        (docked) runs only. Returns True when this run set a new best."""
        got = sum(1 for (_x, _y, g) in self.cores if g)
        key = str(self.level_i)
        if got > int(self.save["cores"].get(key, 0)):
            self.save["cores"][key] = got
            return True
        return False

    def record_flybys(self):
        """Best flyby count for this mission, from docked runs only."""
        key = str(self.level_i)
        if self.flybys_done > int(self.save["flybys"].get(key, 0)):
            self.save["flybys"][key] = self.flybys_done
            return True
        return False

    def record_time(self):
        """Keep the fastest completion time for this mission, from
        docked runs only. The time is the winning flight's own
        duration (launch to dock - aiming and pauses don't count).
        Returns True when this run set a new best; a first finish
        always counts."""
        key = str(self.level_i)
        best = self.save["times"].get(key)
        if best is None or self.flight_time < float(best):
            self.save["times"][key] = round(self.flight_time, 2)
            return True
        return False

    def record_ghost(self, stars):
        """Keep the flight path of the best run as a faint ghost line.
        A run replaces the ghost when it earns more stars, or the same
        stars in fewer burns. Wormhole jumps break the trail with a
        None marker, so the ghost is stored as segments - one per
        stretch between warps - and the path into the first wormhole
        is kept instead of being wiped. Off while the Ghosts setting
        is off: nothing is recorded."""
        if not self.save["settings"].get("ghosts", True):
            return
        key = str(self.level_i)
        old = self.save["ghost"].get(key)
        if old and (old.get("stars", 0) > stars or
                    (old.get("stars", 0) == stars and
                     old.get("burns", 99) <= self.burns_used)):
            return
        segs = []
        for seg in self._segments(self.trail):
            pts = [[round(px), round(py)] for (px, py) in seg[::3]]
            last = [round(seg[-1][0]), round(seg[-1][1])]
            if pts and pts[-1] != last:
                pts.append(last)
            if len(pts) >= 2:
                segs.append(pts)
        if segs:
            self.save["ghost"][key] = {"segs": segs,
                                       "burns": self.burns_used,
                                       "stars": stars}

    def _bump_stat(self, key, n=1):
        """Lifetime stats counter: kept in save["stats"] and written
        out by the next store_save()."""
        st = self.save.setdefault("stats", {k: 0 for k in STAT_KEYS})
        st[key] = int(st.get(key, 0)) + n

    def campaign_totals(self):
        stars = sum(int(self.save["stars"].get(str(i), 0))
                    for i in range(len(LEVELS)))
        cores = sum(int(self.save["cores"].get(str(i), 0))
                    for i in range(len(LEVELS)))
        cores_all = sum(len(lv["cores"]) for lv in LEVELS)
        return stars, 3 * len(LEVELS), cores, cores_all

    def campaign_done(self):
        """True when every default mission has been docked at least
        once - the same bar as the Campaign Complete achievement.
        My levels (and the editor behind it) stays locked until then."""
        stars = self.save.get("stars", {})
        return all(int(stars.get(str(i), 0)) >= 1
                   for i in range(len(LEVELS)))

    # ---------------- level state ----------------
    def load_level(self, idx):
        levels = self.all_levels()
        self.level_i = idx
        lv = levels[idx]
        self.lv = lv
        self.specs = level_specs(lv)
        self.wormholes = level_wormholes(lv)
        self.barriers = level_barriers(lv)
        self.barrier_polys = barriers_at(self.barriers, 0.0)
        self.clock = 0.0
        self.planets = planet_snapshot(self.specs, 0.0)
        # The pad and the dock can move (orbit/path): their positions
        # follow the mission clock, and the probe rides the pad while
        # aiming, so the launch point is wherever the pad is now.
        # A level can have several pads and docks: the lists are the
        # truth, the single specs stay as the first of each (older
        # code - the preview - reads the single form).
        self.start_specs = [normalize_mover(s)
                            for s in level_starts(lv)]
        self.target_specs = [normalize_mover(t)
                             for t in level_targets(lv)]
        self.start_spec = self.start_specs[0]
        self.target_spec = self.target_specs[0]
        # Multi-probe: one probe record per spawn pad. When the
        # level wants fewer probes than pads, a fixed random subset
        # of the pads gets a probe (seeded by the level index, so a
        # retry spawns on the same pads). No two probes share a pad.
        self.probe_par = level_probe_par(lv)
        self.probe_mode = level_probe_mode(lv)
        n_probes = level_probes(lv)
        n_starts = len(self.start_specs)
        if n_probes >= n_starts:
            pad_idx = list(range(n_starts))
        else:
            pad_idx = random.Random(5000 + idx).sample(range(n_starts),
                                                       n_probes)
        self.probes = []
        for pidx in pad_idx:
            px, py = mover_at(self.start_specs[pidx], 0.0)
            self.probes.append({
                "x": float(px), "y": float(py), "vx": 0.0, "vy": 0.0,
                "state": "pad", "pad_idx": pidx, "dock_idx": None,
                "burns": 0, "trail": [], "has_aim": False,
                "angle_deg": 0.0, "power": 150.0, "ftime": 0.0,
                "wh_cd": 0.0, "wh_pair": -1, "facing": 0.0})
        self.active = 0
        self.docked = 0
        self.docked_docks = set()
        self.total_burns = 0
        # sx/sy is the ACTIVE probe's pad (probe 0 may not be on pad
        # 0 when the level spawns fewer probes than pads); tx/ty is
        # the first open dock
        self.sx, self.sy = mover_at(
            self.start_specs[self.probes[0]["pad_idx"]], 0.0)
        self.tx, self.ty = mover_at(self.target_specs[0], 0.0)
        self.core_specs = [_normalize_pickup(c) for c in lv["cores"]]
        self.fuel_specs = [_normalize_pickup(f)
                           for f in lv.get("fuel", [])]
        self.cores = [(mover_at(sp, 0.0)[0], mover_at(sp, 0.0)[1], False)
                      for sp in self.core_specs]
        # numbered cores: when the level sets core_order, every core
        # must be collected in order; otherwise only the cores the
        # editor marked numbered are gated, in the order their
        # stored numbers say (a free core collects any time).
        # _core_numbers maps a gated core's index to the number
        # painted on it; next_core is the gated core due next, or
        # None when all of them are collected.
        self.core_order = bool(lv.get("core_order", False))
        self._core_numbers = _ordered_core_numbers(self.core_specs,
                                                   self.core_order)
        self.next_core = next(iter(self._core_numbers), None)
        self._order_nag = None   # last wrong core the message named
        self.fuel = [(mover_at(sp, 0.0)[0], mover_at(sp, 0.0)[1], False)
                     for sp in self.fuel_specs]
        # a level may set its own flight clock: 25 s by default, the
        # editor's Time field (10-120) when it says otherwise
        self.time_limit = max(10.0, min(120.0, float(
            lv.get("time_limit", FLIGHT_TIMEOUT))))
        # Fuel canisters raise the burn budget for this run only.
        self.burns_cap = int(lv["max_burns"])
        self.burns_used = 0
        self.flight_time = 0.0
        self.state = "aim"           # aim | fly | won | ended
        self.end_reason = None
        self.end_detail = ""
        self.crash_idx = None
        self.paused = False
        self.pause_btn.config(text="Pause (H)")
        self.x, self.y = float(self.sx), float(self.sy)
        self.vx = self.vy = 0.0
        self.trail = []
        self.drag = None
        self.burn_aim = None
        self.angle_deg = 0.0
        self._probe_facing = 0.0   # shaped probe faces the aim (0 = right)
        self.power = 150.0
        self.has_aim = False         # no aim shown until the player aims
        self.wh_cd = 0.0
        self.wh_pair = -1            # pair just warped through (-1: none)
        self.flyby_min = [1e9] * len(self.specs)
        self.flyby_flagged = set()
        self.flybys_done = 0
        self.undo_stack = [[] for _ in self.probes]
        self.particles = []
        self._sync_sliders()
        rng = random.Random(1000 + idx)
        self.stars_far = [(rng.uniform(0, WIDTH), rng.uniform(0, HEIGHT),
                           rng.uniform(0.5, 1.1),
                           rng.choice(("#46609c", "#5f7bb0", "#38507f")))
                          for _ in range(110)]
        self.stars_near = [(rng.uniform(0, WIDTH), rng.uniform(0, HEIGHT),
                            rng.uniform(1.2, 2.1),
                            rng.choice(("#cfe2ff", "#9db9e8", "#ffffff")))
                           for _ in range(45)]
        self.twinkle = []            # (layer, index) pairs lit this beat
        self.message = lv["sub"] + " Drag to aim, then launch."
        self.overlay.place_forget()
        self.draw_static()
        self._create_dyn_items()
        self.sync_ui()

    # ---------------- multi-probe view ----------------
    # The single-probe attributes (self.x, self.state, ...) are a
    # view onto the ACTIVE probe record in self.probes, so the
    # existing input / physics / drawing code keeps working
    # unchanged. Switching probes swaps the view; the record
    # states are "pad" / "fly" / "docked" / "lost" while the view
    # state is "aim" / "fly" / "won" / "ended".
    def _read_view(self):
        """Write the view back into the active probe record."""
        if not getattr(self, "probes", None):
            return
        pr = self.probes[self.active]
        pr["x"], pr["y"] = self.x, self.y
        pr["vx"], pr["vy"] = self.vx, self.vy
        pr["trail"] = list(self.trail)
        pr["has_aim"] = self.has_aim
        pr["angle_deg"], pr["power"] = self.angle_deg, self.power
        pr["ftime"] = self.flight_time
        pr["wh_cd"], pr["wh_pair"] = self.wh_cd, self.wh_pair
        # the facing is per-probe too: a slow probe holds the
        # facing it had, not the one the player set on another
        # probe while Tabbed away (see _update_probe_facing)
        pr["facing"] = self._probe_facing
        # only a probe still in play takes its state from the view:
        # a docked / lost probe keeps that state even when the view
        # is read back while switching to the next probe
        if pr["state"] in ("pad", "fly"):
            if self.state == "aim":
                pr["state"] = "pad"
            elif self.state == "fly":
                pr["state"] = "fly"

    def _write_view(self):
        """Copy the active probe record into the view."""
        if not getattr(self, "probes", None):
            return
        pr = self.probes[self.active]
        self.x, self.y = pr["x"], pr["y"]
        self.vx, self.vy = pr["vx"], pr["vy"]
        self.trail = list(pr["trail"])
        self.has_aim = pr["has_aim"]
        self.angle_deg, self.power = pr["angle_deg"], pr["power"]
        self.flight_time = pr["ftime"]
        self.wh_cd, self.wh_pair = pr["wh_cd"], pr["wh_pair"]
        self._probe_facing = pr.get("facing", 0.0)
        if pr["state"] == "pad":
            self.state = "aim"
        elif pr["state"] == "fly":
            self.state = "fly"

    def _set_active(self, i):
        """Make probe i the active one (swap the view to it)."""
        if not getattr(self, "probes", None) or i == self.active:
            return
        self._read_view()
        self.active = i
        self._write_view()
        self._sync_sliders()
        self.sync_ui()

    def cycle_probe(self):
        """Tab: cycle the active probe among the ones that can still
        be flown (on a pad or already flying). Docked and lost
        probes are skipped. A single-probe level has nothing to
        cycle to. In one-at-a-time (SEQ) mode the player cannot
        switch at all - the game alone drives which probe is
        active, one probe at a time."""
        if self.mode != "play" or self.paused:
            return
        if self.drag is not None:
            # a drag belongs to the active probe: switching
            # mid-drag would hand the drag to another probe's
            # view (its pad), re-aiming that probe's launch
            # instead of the burn being dragged
            return
        if len(self.probes) <= 1 or self.state in ("won", "ended"):
            return
        if self.probe_mode == PROBE_MODE_SEQ:
            self.message = ("One at a time - finish this probe first.")
            return
        cands = [i for i, pr in enumerate(self.probes)
                 if pr["state"] in ("pad", "fly")]
        if len(cands) <= 1:
            return
        nxt = cands[(cands.index(self.active) + 1) % len(cands)] \
            if self.active in cands else cands[0]
        self._set_active(nxt)
        self.message = (f"Probe {nxt + 1} of {len(self.probes)} - "
                        f"{'aim it' if self.state == 'aim' else 'flying'}.")

    def _next_probe_to_activate(self):
        """The next probe the player should control: a probe still
        sitting on its pad first (so it can be launched), else a
        probe already flying (sim mode), else None."""
        for i, pr in enumerate(self.probes):
            if pr["state"] == "pad":
                return i
        for i, pr in enumerate(self.probes):
            if pr["state"] == "fly":
                return i
        return None

    def _all_probes_done(self):
        return all(pr["state"] in ("docked", "lost")
                   for pr in self.probes)

    def goto(self, idx):
        # Validate first: a failed navigation (out of range, a
        # locked campaign mission, or the level already open)
        # must not discard unsaved editor work on its way to
        # doing nothing.
        total = len(self.all_levels())
        if not (0 <= idx < total):
            return
        if idx < len(LEVELS) and idx > self.save["unlocked"]:
            return
        if self.mode == "editor":
            if idx == self.level_i:
                return
            self.exit_editor()
        self.load_level(idx)

    def reset(self):
        if self.mode == "editor":
            return
        self.load_level(self.level_i)

    def _key(self, seq, fn, break_in_play=False):
        """Bind a hotkey that stays silent while the player is typing
        in a text field (level name, description, dialogs). Without
        this, typing 'r' in the level name would reset the mission,
        and typing a space would launch the ship. With
        break_in_play, the binding also swallows the key in play
        mode: Tab is the probe-cycle key, and without the break
        Tk's focus traversal moves focus into the next text box
        after cycling - the next Tab then lands in the box instead
        of cycling, and typing goes into the box. While a text
        box has focus the handler returns early with no break, so
        Tab still moves between boxes while typing."""
        def handler(_event):
            w = self.root.focus_get()
            if isinstance(w, (tk.Entry, tk.Text, tk.Spinbox)):
                return
            fn()
            if break_in_play and self.mode == "play":
                return "break"
        self.root.bind(seq, handler)

    def _on_wheel_guarded(self, event):
        """Mouse wheel, ignored while a text field has focus so
        scrolling over the editor's name box can't resize a planet."""
        w = self.root.focus_get()
        if isinstance(w, (tk.Entry, tk.Text, tk.Spinbox)):
            return
        self.on_wheel(event)

    def toggle_pause(self):
        if self.mode == "editor" or self.state in ("won", "ended"):
            return
        self.paused = not self.paused
        self.pause_btn.config(text="Resume (H)" if self.paused
                              else "Pause (H)")
        if self.paused:
            self.message = "Paused. H to resume."

    def _click_defocus(self, event):
        """Clicking anywhere that is not a text box drops keyboard
        focus to the window itself: the insert caret disappears,
        keystrokes stop going into the box, and the game hotkeys
        work again (they stay silent while a text box has focus -
        see _key). Clicking INTO a text box is left alone: the
        box's own class binding focuses it first, and this
        handler runs after it, so the isinstance check sees the
        box. A Menubutton (the editor's probe-mode dropdown) is
        left alone too: its posted menu owns the keyboard while
        it is open. Focus-only: nothing here eats or re-routes
        the click, so buttons, sliders, canvas drags and list
        selections all still work. The move generates a real
        FocusOut on the box, so its commit/clamp runs and the
        white typing tint clears."""
        w = event.widget
        if isinstance(w, (tk.Entry, tk.Text, tk.Spinbox,
                          tk.Menubutton)):
            return
        try:
            w.winfo_toplevel().focus_set()
        except tk.TclError:
            pass

    def _on_focus_out(self, event):
        """Auto-pause a flight when the window loses focus (alt-tab),
        so the 25-second clock doesn't eat the run. Only mid-flight;
        the Pause on unfocus setting turns it off. In sim mode the
        active probe can be sitting on its pad (state "aim") while
        another probe is still flying, so the check is whether the
        view is flying OR any probe record is flying - the old
        state == "fly" test alone let the run keep going while the
        player was alt-tabbed. Only a FocusOut on the window
        itself counts: a child widget losing focus to another
        widget in this window (typing in a box, then clicking
        the canvas - see _click_defocus) also reaches this
        binding through bindtags, and that must not pause."""
        if event.widget is not self.root:
            return
        if self.mode != "play" or self.paused:
            return
        if self.state != "fly" and not any(
                pr.get("state") == "fly" for pr in self.probes):
            return
        if not self.save["settings"].get("pause_on_unfocus", True):
            return
        self.toggle_pause()

    def _sound_toggled(self):
        self.beeper.enabled = self.sound_var.get()
        self.save["settings"]["sound"] = bool(self.sound_var.get())
        self.store_save()

    def _preview_toggled(self):
        self.save["settings"]["preview"] = bool(self.preview_var.get())
        self.store_save()

    def _ghosts_toggled(self):
        self.save["settings"]["ghosts"] = bool(self.ghosts_var.get())
        self.store_save()

    def _opt_toggled(self, key):
        """One handler for the extra settings row: store the toggle,
        then let the next frame redraw (grid / routes / labels follow
        their settings in draw_frame)."""
        self.save["settings"][key] = bool(self._opt_vars[key].get())
        self.store_save()
        if key == "effects" and not self.save["settings"][key]:
            # Un-light any twinkling stars right away instead of
            # leaving them bright until the next twinkle beat.
            for item, base in self._lit:
                try:
                    self.canvas.itemconfig(item, fill=base)
                except tk.TclError:
                    pass
            self._lit = []
            self.twinkle = []
            self._twinkle_dirty = False
        self.sync_ui()

    # ---------------- undo ----------------
    def push_undo(self):
        """Snapshot the flight just before a burn (or the launch), so U
        can take it back. The stack is per probe: undo only ever
        restores the ACTIVE probe, never another one. The snapshot
        also keeps the OTHER probes' records, so undoing in sim mode
        rewinds the whole field (planets and every flying probe) to
        the same clock instead of rewinding the planets while the
        other probes stay in the future."""
        self.undo_stack[self.active].append({
            "state": self.state, "x": self.x, "y": self.y,
            "vx": self.vx, "vy": self.vy, "burns": self.burns_used,
            "total": self.total_burns,
            "pburns": self.probes[self.active]["burns"],
            "time": self.flight_time, "clock": self.clock,
            "cores": tuple(g for (_x, _y, g) in self.cores),
            "next_core": self.next_core,
            "fuel": tuple(g for (_x, _y, g) in self.fuel),
            "cap": self.burns_cap,
            "trail": list(self.trail), "flyby": list(self.flyby_min),
            "flagged": set(self.flyby_flagged), "wh_cd": self.wh_cd,
            "wh_pair": self.wh_pair,
            "angle": self.angle_deg, "power": self.power,
            "has_aim": self.has_aim, "facing": self._probe_facing,
            "probes": [{k: (list(v) if isinstance(v, list) else v)
                        for k, v in pr.items()}
                       for pr in self.probes]})

    def undo(self):
        if self.mode != "play" or self.paused or self.state == "won":
            # no undo after a win: the stars and records are already
            # written, and popping a snapshot would bring the flight
            # back to life underneath the win overlay. After a crash,
            # a lost probe or a timeout, undo is the way back: it
            # restores the flight to just before the last burn.
            return
        if not self.undo_stack[self.active]:
            self.message = "Nothing to undo."
            return
        snap = self.undo_stack[self.active].pop()
        self.state = snap["state"]
        self.x, self.y = snap["x"], snap["y"]
        self.vx, self.vy = snap["vx"], snap["vy"]
        self.burns_used = snap["burns"]
        self.total_burns = snap["total"]
        self.probes[self.active]["burns"] = snap["pburns"]
        self.probes[self.active]["state"] = \
            "pad" if snap["state"] == "aim" else "fly"
        self.flight_time = snap["time"]
        self.probes[self.active]["ftime"] = snap["time"]
        self.clock = snap["clock"]
        self.planets = planet_snapshot(self.specs, self.clock)
        self.sx, self.sy = mover_at(self.start_spec, self.clock)
        self.tx, self.ty = mover_at(self.target_spec, self.clock)
        self.cores = [(cx, cy, got)
                      for (cx, cy, _g), got in zip(self.cores, snap["cores"])]
        self.next_core = snap["next_core"]
        self._order_nag = None
        self.fuel = [(fx, fy, got)
                     for (fx, fy, _g), got in zip(self.fuel, snap["fuel"])]
        self.burns_cap = snap["cap"]
        self.trail = snap["trail"]
        self.flyby_min = snap["flyby"]
        self.flyby_flagged = snap["flagged"]
        self.wh_cd = snap["wh_cd"]
        self.wh_pair = snap["wh_pair"]
        self.angle_deg, self.power = snap["angle"], snap["power"]
        self.has_aim = snap["has_aim"]
        # the facing rewinds with the snapshot too: undoing to a
        # slow state restores the facing from snapshot time, not
        # the post-burn facing the probe has now
        self._probe_facing = snap.get("facing", 0.0)
        self.probes[self.active]["facing"] = self._probe_facing
        # the other probes rewind with the clock too (sim mode):
        # a probe still in play (pad / fly) goes back to its
        # snapshot; a docked or lost probe keeps its outcome, so
        # undo can never undock one
        for j, saved in enumerate(snap.get("probes", [])):
            if j == self.active or j >= len(self.probes):
                continue
            if self.probes[j]["state"] not in ("pad", "fly"):
                continue
            self.probes[j].update(
                {k: (list(v) if isinstance(v, list) else v)
                 for k, v in saved.items()})
        self.end_reason = None
        self.end_detail = ""
        self.crash_idx = None
        self.drag = None
        self.burn_aim = None
        self.overlay.place_forget()
        if self.state == "aim":
            self.message = "Launch undone - aim again, SPACE to launch."
        else:
            self.message = (f"Burn "
                            f"#{self.probes[self.active]['burns'] + 1} "
                            f"undone. Drag to aim a different burn.")
        self._sync_sliders()
        self.sync_ui()

    # ---------------- aiming ----------------
    def aim_velocity(self):
        r = math.radians(self.angle_deg)
        return math.cos(r) * self.power, math.sin(r) * self.power

    def _sync_sliders(self):
        self._syncing = True
        self.angle_var.set(self.angle_deg)
        self.power_var.set(self.power)
        self._syncing = False
        self._last_applied_aim = (self.angle_deg, self.power)
        self._sync_aim_boxes()

    def _sync_aim_boxes(self):
        """Show the current aim in the typeable Angle/Power boxes:
        a box the user is typing in is left alone, but its
        committed baseline is still recorded, so the typing tint
        compares against the true aim (see _box_key_typed)."""
        if hasattr(self, "angle_entry"):
            self._box_committed["angle"] = "%.2f" % self.angle_deg
            if self.root.focus_get() is not self.angle_entry:
                self._box_set_text(self.angle_entry, "angle",
                                   "%.2f" % self.angle_deg)
        if hasattr(self, "power_entry"):
            self._box_committed["power"] = "%.2f" % self.power
            if self.root.focus_get() is not self.power_entry:
                self._box_set_text(self.power_entry, "power",
                                   "%.2f" % self.power)

    def _slider_moved(self, _value):
        if self._syncing:
            return
        angle = float(self.angle_var.get())
        power = float(self.power_var.get())
        self._sync_aim_boxes_for(angle, power)
        if self._apply_slider_aim(angle, power):
            return
        # The aim cannot move right now (paused, won / ended, or
        # the burn budget spent): put the sliders and the boxes
        # back to the last aim that did apply, instead of showing
        # a drag that never happened.
        old_angle, old_power = getattr(
            self, "_last_applied_aim", (self.angle_deg, self.power))
        self._syncing = True
        try:
            self.angle_var.set(old_angle)
            self.power_var.set(old_power)
        finally:
            self._syncing = False
        self._sync_aim_boxes_for(old_angle, old_power)

    def _sync_aim_boxes_for(self, angle, power):
        """Show a slider drag in the typeable boxes live (a box the
        user is typing in is left alone - same rule as the scale
        sliders)."""
        if hasattr(self, "angle_entry"):
            self._box_committed["angle"] = "%.2f" % angle
            if self.root.focus_get() is not self.angle_entry:
                self._box_set_text(self.angle_entry, "angle",
                                   "%.2f" % angle)
        if hasattr(self, "power_entry"):
            self._box_committed["power"] = "%.2f" % power
            if self.root.focus_get() is not self.power_entry:
                self._box_set_text(self.power_entry, "power",
                                   "%.2f" % power)

    def _apply_slider_aim(self, angle, power):
        """The aim itself, shared by the sliders and the typeable
        boxes: in "aim" the values are the launch, in "fly" they
        aim a correction burn (up to the burn cap). Returns True
        when the aim actually moved: while paused, after a win /
        run end, or with the burn budget spent, the aim cannot
        move - and the caller must put the box / slider back
        instead of showing a value the aim does not have."""
        if self.paused or self.mode != "play":
            return False
        if self.state == "aim":
            self.angle_deg = angle
            self.power = power
            self.has_aim = True
        elif self.state == "fly" and \
                self.probes[self.active]["burns"] < self.burns_cap:
            # The sliders aim correction burns too: angle = direction,
            # power scales the burn strength up to the drag cap. Stored
            # as a burn-aim point so the preview and SPACE work as usual.
            r = math.radians(angle)
            dv = power / POWER_MAX * BURN_CAP_LEN * BURN_SCALE
            self.burn_aim = (self.x + math.cos(r) * dv / BURN_SCALE,
                             self.y + math.sin(r) * dv / BURN_SCALE)
            self.message = "Burn aimed with the sliders - SPACE to fire."
        else:
            return False
        self._last_applied_aim = (angle, power)
        return True

    def _angle_box_changed(self):
        """Commit the typed angle: hundredths only, -180..180
        (above clamps to 180, below to -180); bad text resets the
        box to the current aim, like the scale boxes. The slider
        follows the box, and the aim itself follows the slider
        rules (launch aim, or a burn aim mid-flight)."""
        v = _parse_hundredths(self.angle_entry.get(),
                              allow_negative=True)
        if v is None:
            self._box_set_text(self.angle_entry, "angle",
                               "%.2f" % float(self.angle_var.get()))
            return
        new = round(max(-180.0, min(180.0, v)), 2)
        old_angle = float(self.angle_var.get())
        self.angle_var.set(new)
        self._box_set_text(self.angle_entry, "angle", "%.2f" % new)
        if not self._apply_slider_aim(new, float(self.power_var.get())):
            # The aim cannot move right now (paused, won / ended,
            # or the burn budget spent): the typed value never
            # applied, so put the box back to the true aim instead
            # of showing a value the aim does not have.
            self.angle_var.set(old_angle)
            self._box_set_text(self.angle_entry, "angle",
                               "%.2f" % old_angle)
            return

    def _power_box_changed(self):
        """Commit the typed power: hundredths only, 40..240 (above
        clamps to 240, below to 40); bad text resets the box to
        the current power, like the scale boxes."""
        v = _parse_hundredths(self.power_entry.get())
        if v is None:
            self._box_set_text(self.power_entry, "power",
                               "%.2f" % float(self.power_var.get()))
            return
        new = round(max(POWER_MIN, min(POWER_MAX, v)), 2)
        old_power = float(self.power_var.get())
        self.power_var.set(new)
        self._box_set_text(self.power_entry, "power", "%.2f" % new)
        if not self._apply_slider_aim(float(self.angle_var.get()), new):
            # See _angle_box_changed: a typed value that cannot
            # apply must not sit in the box as if it had.
            self.power_var.set(old_power)
            self._box_set_text(self.power_entry, "power",
                               "%.2f" % old_power)
            return

    def aim_from_point(self, mx, my):
        if self.paused or self.mode != "play":
            return   # the aim cannot move while paused (see
                     # _apply_slider_aim); the mouse handlers gate
                     # on paused too, but the method itself must
                     # not move the aim either - a release that
                     # lands while paused reaches it through
                     # _release_at
        dx, dy = mx - self.x, my - self.y
        dist = math.hypot(dx, dy)
        if dist < 6:
            return
        self.angle_deg = math.degrees(math.atan2(dy, dx))
        self.power = max(POWER_MIN, min(POWER_MAX, round(dist * AIM_SCALE)))
        self.has_aim = True
        self._sync_sliders()

    def nudge_aim(self, d_ang, d_power):
        if self.state != "aim" or self.paused or self.mode != "play":
            return
        if not self.has_aim:
            self.angle_deg, self.power = 0.0, 150.0
            self.has_aim = True
        self.angle_deg = max(-180.0, min(180.0, self.angle_deg + d_ang))
        self.power = max(POWER_MIN, min(POWER_MAX, self.power + d_power))
        self._sync_sliders()

    def on_double_click(self, event):
        """Double-click a planet or a barrier in the editor to
        rename it. The first click of the pair starts a drag, so
        clear it. In play mode a quick second press arrives as a
        Double event instead of a ButtonPress (a third as Triple):
        without this, a fast re-press to re-aim would silently
        start no drag, so the Double/Triple is treated as a press
        there."""
        if self.mode != "editor":
            self.on_press(event)
            return
        if self.editor is None:
            return
        gx, gy = event.x / self.S, event.y / self.S
        ed = self.editor
        for i, p in enumerate(ed["planets"]):
            if p.get("shape"):
                # a shaped planet is its polygon, not its
                # bounding circle (same test as Select)
                pts = shape_abs_points(p["x"], p["y"], p["shape"])
                hit = point_in_polygon(gx, gy, pts) \
                    or dist_to_poly(gx, gy, pts) <= 4
            else:
                hit = math.hypot(gx - p["x"],
                                 gy - p["y"]) <= p["r"] + 4
            if hit:
                self._ed_cancel_pending_shapes()
                ed["sel"] = [("planet", i)]
                ed["motion_sel"] = ("planet", i)
                self.rename_planet()
                return
        for i, b in enumerate(ed["barriers"]):
            if point_in_polygon(gx, gy, _barrier_poly(b)):
                self._ed_cancel_pending_shapes()
                ed["sel"] = [("barrier", i)]
                ed["motion_sel"] = ("barrier", i)
                self.rename_planet()
                return

    def on_press(self, event):
        gx, gy = event.x / self.S, event.y / self.S
        if self.mode == "editor":
            self.ed_press(gx, gy, shift=bool(event.state & 0x1))
            return
        if self.paused:
            return
        # clicking another probe makes it the active one (sim mode):
        # a flying probe within 14 px, or a pad probe on its pad
        if len(self.probes) > 1 and self.state in ("aim", "fly"):
            for i, pr in enumerate(self.probes):
                if i == self.active or pr["state"] not in ("pad", "fly"):
                    continue
                if math.hypot(gx - pr["x"], gy - pr["y"]) <= 14:
                    if self.probe_mode == PROBE_MODE_SEQ:
                        # one at a time: a click on another probe
                        # must not steal the active probe - and it
                        # must not start a drag-aim from that point
                        # either, so refuse and stop here
                        self.message = ("One at a time - finish this "
                                        "probe first.")
                        return
                    self._set_active(i)
                    self.message = (f"Probe {i + 1} of "
                                    f"{len(self.probes)} - "
                                    f"{'aim it' if self.state == 'aim' else 'flying'}.")
                    return
        if self.state == "aim":
            self.drag = (gx, gy)
            self.aim_from_point(gx, gy)
        elif self.state == "fly":
            if self.probes[self.active]["burns"] >= self.burns_cap:
                self.message = ("No burns left - this flight is ballistic "
                                "now. Ride it out or reset.")
                return
            self.drag = (gx, gy)
            self.message = "Aiming correction burn - time frozen."

    def on_drag(self, event):
        gx, gy = event.x / self.S, event.y / self.S
        if self.mode == "editor":
            self.ed_drag(gx, gy)
            return
        if self.drag is None or self.paused:
            return
        self.drag = (gx, gy)
        if self.state == "aim":
            self.aim_from_point(gx, gy)

    def on_release(self, event):
        self._release_at(event.x / self.S, event.y / self.S)

    def on_release_anywhere(self, event):
        # A release that lands off the canvas (over the HUD, outside the
        # window) never reaches the canvas binding - without this, the
        # drag would stay "held" forever and flight would freeze.
        if self.drag is None and self.mode != "editor":
            return
        self._release_at((event.x_root - self.canvas.winfo_rootx()) / self.S,
                         (event.y_root - self.canvas.winfo_rooty()) / self.S)

    def _release_at(self, x, y):
        # Releasing the mouse NEVER fires anything - it only finishes
        # the aim. SPACE is the one and only trigger.
        if self.mode == "editor":
            self.ed_release(x, y)
            return
        if self.drag is None:
            return
        if self.paused:
            # A drag started before the pause must not move the aim
            # (or set a burn aim) when the mouse is released while
            # paused: the aim cannot move while paused, and the drag
            # is over - the mouse was let go - so it is cleared
            # instead of resuming stale on unpause.
            self.drag = None
            return
        self.drag = None
        if self.state == "aim":
            self.aim_from_point(x, y)
        elif self.state == "fly":
            self.burn_aim = (x, y)

    def on_wheel(self, event):
        if self.mode == "editor":
            gx, gy = event.x / self.S, event.y / self.S
            self.ed_wheel(gx, gy, 1 if event.delta > 0 else -1,
                          shift=bool(event.state & 0x1))

    def space_action(self):
        """SPACE is the only trigger: launch while aiming, or fire the
        burn that has been aimed."""
        if self.paused or self.mode != "play":
            return
        if self.state == "aim":
            self.launch()
        elif self.state == "fly":
            point = self.drag if self.drag is not None else self.burn_aim
            if point is not None:
                self.drag = None
                self.burn_aim = None
                self.fire_burn(point[0], point[1])

    def launch(self):
        if self.state != "aim":
            return
        if not self.has_aim:
            self.message = "Aim first - drag or use the sliders."
            return
        pad_spec = self.start_specs[self.probes[self.active]["pad_idx"]]
        if not pulse_on(pad_spec.get("pulse"), self.clock):
            # the pad is off: the probe waits on it (no burn spent,
            # no handoff) until the pulse comes back on
            self.message = "Pad is off - wait for the pulse."
            return
        self.push_undo()
        self.vx, self.vy = self.aim_velocity()
        self.state = "fly"
        self.probes[self.active]["state"] = "fly"
        self.drag = None
        # the launch is burn #1 for this probe; the star rating
        # uses the TOTAL burns across all probes in the attempt
        self.probes[self.active]["burns"] = 1
        self.total_burns += 1
        self.burns_used = self.total_burns
        self.flight_time = 0.0
        self.probes[self.active]["ftime"] = 0.0
        self.probes[self.active]["wh_cd"] = 0.0
        self.probes[self.active]["wh_pair"] = -1
        self.wh_cd = 0.0
        self.wh_pair = -1
        self._bump_stat("flights")
        self._bump_stat("burns")
        self.store_save()
        self.message = ("Launched - burn #1 spent. Drag to aim a "
                        "correction burn; SPACE to fire it.")
        self.beeper.launch()
        self.sync_ui()

    def burn_dv(self, mx, my):
        dx, dy = mx - self.x, my - self.y
        dist = math.hypot(dx, dy)
        if dist > BURN_CAP_LEN:
            dx, dy = dx / dist * BURN_CAP_LEN, dy / dist * BURN_CAP_LEN
        return dx * BURN_SCALE, dy * BURN_SCALE

    def fire_burn(self, mx, my):
        # the burn budget is per probe: each probe gets burns_cap
        # burns of its own, so a second probe is not punished for
        # what the first one spent
        if self.probes[self.active]["burns"] >= self.burns_cap:
            self.message = "No burns left!"
            return
        dvx, dvy = self.burn_dv(mx, my)
        if math.hypot(dvx, dvy) <= BURN_MIN_DV:
            self.message = "Burn cancelled - drag farther from the probe."
            return
        self.push_undo()
        self.vx += dvx
        self.vy += dvy
        # A burn is a deliberate change of direction: face the new
        # trajectory at once, even when the burn leaves the probe
        # crawling below FACING_MIN_SPEED - the per-tick hold in
        # _update_probe_facing would otherwise keep the old facing
        # while the probe creeps off in its new direction (seen
        # live: a burn to 4.8 px/s at -72 deg kept pointing 0 deg
        # forever in empty space). The hold still governs the
        # ticks after, so a slow probe under gravity keeps this
        # facing until it speeds back up instead of jittering.
        if math.hypot(self.vx, self.vy) > FACING_BURN_MIN_SPEED:
            self._probe_facing = math.degrees(
                math.atan2(self.vy, self.vx))
        self.probes[self.active]["burns"] += 1
        self.total_burns += 1
        self.burns_used = self.total_burns
        self._bump_stat("burns")
        self.store_save()
        left = self.burns_cap - self.probes[self.active]["burns"]
        self.message = (f"Burn #{self.probes[self.active]['burns']} "
                        f"fired. {left} left.")
        self.beeper.burn()
        self.sync_ui()

    # ---------------- particles ----------------
    def spawn_particles(self, x, y, family, count, speed=60.0, life=0.5,
                        base_vx=0.0, base_vy=0.0, size=3.5):
        if not self.save["settings"].get("effects", True):
            return   # Effects off: no exhaust, warp, core or win bursts
        for _ in range(count):
            if len(self.particles) >= 48:
                return
            ang = random.uniform(0, math.tau)
            spd = speed * random.uniform(0.3, 1.0)
            self.particles.append({
                "x": x, "y": y,
                "vx": base_vx + math.cos(ang) * spd,
                "vy": base_vy + math.sin(ang) * spd,
                "life": life * random.uniform(0.6, 1.1), "max": life,
                "family": family, "size": size})

    def update_particles(self, dt):
        alive = []
        for p in self.particles:
            p["life"] -= dt
            if p["life"] <= 0:
                continue
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["vx"] *= 0.94
            p["vy"] *= 0.94
            alive.append(p)
        self.particles = alive

    # ---------------- simulation ----------------
    def _refresh_pickups(self):
        """Moving cores and fuel ride the mission clock like the
        planets do. Their canvas items and pickup checks read
        self.cores / self.fuel, so refresh those positions here and
        keep only the collected flags."""
        self.cores = [(mx, my, got) for (mx, my), (_x, _y, got) in
                      zip((mover_at(sp, self.clock)
                           for sp in self.core_specs), self.cores)]
        self.fuel = [(mx, my, got) for (mx, my), (_x, _y, got) in
                     zip((mover_at(sp, self.clock)
                          for sp in self.fuel_specs), self.fuel)]

    def tick(self):
        # Schedule the next frame FIRST: if anything below ever throws,
        # the game loop still survives instead of freezing mid-flight.
        self.root.after(TICK_MS, self.tick)
        if self.mode == "editor":
            if getattr(self, "ed_dirty", False):
                self.ed_dirty = False
                self.draw_editor()
            return
        dt_frame = 1.0 / 60.0
        aiming_burn = self.drag is not None or self.burn_aim is not None
        running = not self.paused and self.state in ("aim", "fly")
        if running and not (self.state == "fly" and aiming_burn):
            self.clock += dt_frame
            self.planets = planet_snapshot(self.specs, self.clock)
            # the pads and docks ride the same clock as the planets:
            # sx/sy is the ACTIVE probe's pad, tx/ty the first open
            # dock (the preview aims at it)
            self.sx, self.sy = mover_at(
                self.start_specs[self.probes[self.active]["pad_idx"]],
                self.clock)
            self.tx, self.ty = mover_at(self._first_open_dock_spec(),
                                        self.clock)
            # moving barriers ride it too
            self.barrier_polys = barriers_at(self.barriers, self.clock)
            # moving cores and fuel ride it too
            self._refresh_pickups()
            if self.state == "aim":
                # the probe sits on the pad: a moving pad carries it
                self.x, self.y = self.sx, self.sy
            # probes still on a pad ride it (in sim mode the others
            # sit on their pads while one flies)
            for pr in self.probes:
                if pr["state"] == "pad":
                    pr["x"], pr["y"] = mover_at(
                        self.start_specs[pr["pad_idx"]], self.clock)
        if self.state == "fly" and not aiming_burn and not self.paused:
            self.flight_time += dt_frame
            self.probes[self.active]["ftime"] = self.flight_time
            # a moving wormhole pair is evaluated on the mission clock
            wh_now = wormholes_at(self.wormholes, self.clock) \
                if self.wormholes else ()
            for _ in range(2):
                self.x, self.y, self.vx, self.vy = step_physics(
                    self.x, self.y, self.vx, self.vy, self.planets, PHYS_DT)
                self.wh_cd = max(0.0, self.wh_cd - PHYS_DT)
                if wh_now:
                    nx, ny, warped, k = wormhole_step(
                        self.x, self.y, wh_now,
                        skip=self.wh_pair if self.wh_cd > 0.0 else -1,
                        entries=self.wormholes, t=self.clock)
                    if warped:
                        self.x, self.y = nx, ny
                        self.wh_cd = WORMHOLE_COOLDOWN
                        self.wh_pair = k
                        # Mark the jump instead of wiping the trail: the
                        # old self.trail = [] here is why ghosts never
                        # kept the path into the first wormhole.
                        self.trail.append(None)
                        self.spawn_particles(nx, ny, "warp", 10,
                                             speed=80.0, life=0.45)
                        self.beeper.warp()
                        self.message = "Wormhole! Velocity kept."
                self.check_events()
                if self.state != "fly":
                    break
            if self.state == "fly":
                self.trail.append((self.x, self.y))
                self.trail = self.trail[-TRAIL_MAX:]
                self.spawn_particles(
                    self.x, self.y, "engine", 2, speed=14.0, life=0.35,
                    base_vx=-self.vx * 0.25, base_vy=-self.vy * 0.25,
                    size=3.0)
                if self.flight_time > self.time_limit:
                    self._on_probe_lost("timeout")
                self._read_view()
        # sim mode: the other flying probes keep flying while the
        # player aims or launches the next one (seq mode has only
        # one flying probe at a time, so this is a no-op there).
        # The gate matches the clock gate above: while the player
        # aims a LAUNCH (state "aim") the clock runs, so the flying
        # probes run too; while the player aims a BURN (state "fly")
        # the clock stops, so they freeze with everything else.
        # The old gate (not aiming_burn) froze the flying probes
        # during a launch aim while the planets kept moving.
        if self.probe_mode == PROBE_MODE_SIM and not self.paused \
                and self.state in ("aim", "fly") \
                and not (self.state == "fly" and aiming_burn):
            self._step_sim_probes(dt_frame)
            self._read_view()
        if not self.paused:
            self.update_particles(dt_frame)
        self.draw_frame()
        # Reconfiguring widgets every frame makes the window flicker on
        # Windows - the HUD only needs ~10 updates a second. (Events like
        # launch / burn / win still call sync_ui directly, instantly.)
        self._tick_count += 1
        if self._tick_count % 6 == 0:
            self.sync_ui()
        if self._tick_count % 15 == 0 and not self.paused \
                and self.save["settings"].get("effects", True):
            # starfield twinkle: relight a few stars in a brighter shade
            rng = random.Random(self._tick_count)
            self.twinkle = [(rng.random() < 0.5, rng.randrange(110))
                            for _ in range(6)]
            self._twinkle_dirty = True

    def _first_open_dock_spec(self):
        """The first dock with no probe in it (the preview aims at
        it); the first dock when every dock is filled."""
        for di, spec in enumerate(self.target_specs):
            if di not in self.docked_docks:
                return spec
        return self.target_specs[0]

    def _open_dock_specs(self):
        """The specs of every dock with no probe in it (the preview
        checks all of them - a shot that docks in the second dock
        must still turn green); the first dock when every dock is
        filled."""
        open_specs = [spec for di, spec in enumerate(self.target_specs)
                      if di not in self.docked_docks]
        return open_specs or [self.target_specs[0]]

    def _step_sim_probes(self, dt_frame):
        """Step every flying probe that is not the active one (sim
        mode): physics, wormhole, hit check, pickups, timeout. The
        view is untouched - these records move on their own,
        including their facing: gravity bends a probe while the
        player is Tabbed away, so the record tracks the velocity
        with the same rule as the active probe (see
        _update_probe_facing)."""
        # a moving wormhole pair is evaluated on the mission clock
        wh_now = wormholes_at(self.wormholes, self.clock) \
            if self.wormholes else ()
        for i, pr in enumerate(self.probes):
            if i == self.active or pr["state"] != "fly":
                continue
            pr["ftime"] += dt_frame
            for _ in range(2):
                pr["x"], pr["y"], pr["vx"], pr["vy"] = step_physics(
                    pr["x"], pr["y"], pr["vx"], pr["vy"], self.planets,
                    PHYS_DT)
                pr["wh_cd"] = max(0.0, pr["wh_cd"] - PHYS_DT)
                if wh_now:
                    nx, ny, warped, k = wormhole_step(
                        pr["x"], pr["y"], wh_now,
                        skip=pr["wh_pair"] if pr["wh_cd"] > 0.0 else -1,
                        entries=self.wormholes, t=self.clock)
                    if warped:
                        pr["x"], pr["y"] = nx, ny
                        pr["wh_cd"] = WORMHOLE_COOLDOWN
                        pr["wh_pair"] = k
                        pr["trail"].append(None)
                        self.spawn_particles(nx, ny, "warp", 10,
                                             speed=80.0, life=0.45)
                        self.beeper.warp()
                # a close flyby counts whoever flies it
                for j, p in enumerate(self.planets):
                    d = planet_surface_dist(pr["x"], pr["y"], p)
                    if d < self.flyby_min[j]:
                        self.flyby_min[j] = d
                    if d <= FLYBY_RANGE and j not in self.flyby_flagged:
                        self.flyby_flagged.add(j)
                        self.beeper.flyby()
                        self.message = "Close flyby! Skimmed a planet."
                outcome, info = self._probe_hit(pr["x"], pr["y"])
                if outcome == "crash":
                    if self._on_probe_lost("crash", info, pr=pr):
                        return   # the level is over
                    break
                if outcome == "dock":
                    if self._on_probe_docked(info, pr=pr):
                        return   # the level is over
                    break
                if outcome == "lost":
                    if self._on_probe_lost("lost", pr=pr):
                        return   # the level is over
                    break
                self._collect_pickups(pr["x"], pr["y"])
            if pr["state"] != "fly":
                continue
            # sim facing: a non-active flying probe bends under
            # gravity while Tabbed away, so track its velocity in
            # the record - same rule as the active probe (above
            # FACING_MIN_SPEED it follows the velocity, below it
            # the last facing holds, so the shape never jitters).
            # The burn rule (FACING_BURN_MIN_SPEED) is for burns
            # only and does not apply here; per-probe, so one
            # probe's bend never touches another's record. Tabbing
            # back then shows the bent direction at once, with no
            # one-frame stale flash - and while slow it holds the
            # last above-5 direction, exactly as if it had stayed
            # active the whole time.
            if math.hypot(pr["vx"], pr["vy"]) > FACING_MIN_SPEED:
                pr["facing"] = math.degrees(
                    math.atan2(pr["vy"], pr["vx"]))
            pr["trail"].append((pr["x"], pr["y"]))
            pr["trail"] = pr["trail"][-TRAIL_MAX:]
            self.spawn_particles(pr["x"], pr["y"], "engine", 2,
                                 speed=14.0, life=0.35,
                                 base_vx=-pr["vx"] * 0.25,
                                 base_vy=-pr["vy"] * 0.25, size=3.0)
            if pr["ftime"] > self.time_limit:
                self._on_probe_lost("timeout", pr=pr)

    def _probe_hit(self, x, y):
        """("crash", label) / ("dock", dock_idx) / ("lost", None) /
        (None, None) for a probe at (x, y). A dock that already has
        a probe in it does not count - the probe must dock in a
        different, empty one."""
        for p in self.planets:
            if planet_crashed(x, y, p):
                return "crash", p[5]
        if self.barrier_polys:
            # only the barriers whose pulse is ON at the clock are
            # solid; an OFF barrier lets the probe pass through
            active = [poly for poly, e in zip(self.barrier_polys,
                                              self.barriers)
                      if pulse_on(e.get("pulse")
                                  if isinstance(e, dict) else None,
                                  self.clock)]
            if active and point_in_barriers(x, y, active):
                return "crash", "a barrier"
        for di, spec in enumerate(self.target_specs):
            if di in self.docked_docks:
                continue
            if not pulse_on(spec.get("pulse"), self.clock):
                continue   # an OFF dock does not dock
            tx, ty = mover_at(spec, self.clock)
            if (x - tx) ** 2 + (y - ty) ** 2 < dock_r(spec) ** 2:
                return "dock", di
        if x < -LOST_MARGIN or x > WIDTH + LOST_MARGIN \
                or y < -LOST_MARGIN or y > HEIGHT + LOST_MARGIN:
            return "lost", None
        return None, None

    def _collect_pickups(self, x, y):
        """Cores and fuel at (x, y): shared by every probe, so any
        probe can collect them (cores are collected once)."""
        for i, (cx, cy, got) in enumerate(self.cores):
            if not got and pulse_on(self.core_specs[i].get("pulse"),
                                    self.clock) \
                    and (x - cx) ** 2 + (y - cy) ** 2 \
                    <= core_r(self.core_specs[i]) ** 2:
                if self.next_core is not None \
                        and i in self._core_numbers \
                        and i != self.next_core:
                    # a numbered core out of turn: not a pickup,
                    # just a nudge (once per core, so the message
                    # doesn't spam every tick)
                    if self._order_nag != i:
                        self._order_nag = i
                        self.message = (
                            "Collect core "
                            f"{self._core_numbers[self.next_core]} "
                            "first.")
                    continue
                self.cores[i] = (cx, cy, True)
                if i == self.next_core:
                    # the next due core is the uncollected gated
                    # core with the smallest number, not the next
                    # one in list order (numbers follow the order
                    # the cores were numbered in)
                    rest = sorted(
                        [j for j in self._core_numbers
                         if not self.cores[j][2]],
                        key=lambda j: self._core_numbers[j])
                    self.next_core = rest[0] if rest else None
                self._order_nag = None
                self._bump_stat("cores")
                self.store_save()
                self.spawn_particles(cx, cy, "core", 8, speed=70.0,
                                     life=0.45)
                self.beeper.core()
        for i, (fx, fy, got) in enumerate(self.fuel):
            if not got and pulse_on(self.fuel_specs[i].get("pulse"),
                                    self.clock) \
                    and (x - fx) ** 2 + (y - fy) ** 2 \
                    <= fuel_r(self.fuel_specs[i]) ** 2:
                # a fuel canister buys one more correction burn,
                # for this run only - the budget resets on retry
                self.fuel[i] = (fx, fy, True)
                self.burns_cap += 1
                self.spawn_particles(fx, fy, "core", 8, speed=70.0,
                                     life=0.45)
                self.beeper.core()
                self.message = "Fuel canister! +1 burn."

    def _on_probe_docked(self, dock_idx, pr=None):
        """A probe docked in dock dock_idx (the active one by
        default). Counts the dock, and either wins the level, ends
        it lost (nothing left to fly), or hands control to the next
        probe. Returns True when the level is over."""
        if pr is None:
            pr = self.probes[self.active]
        is_active = pr is self.probes[self.active]
        if is_active:
            self._read_view()
        pr["state"] = "docked"
        pr["dock_idx"] = dock_idx
        self.docked += 1
        self.docked_docks.add(dock_idx)
        if self.docked >= self.probe_par:
            # the win overlay and the ghost read the view: point it
            # at the docking probe so its trail becomes the ghost
            if not is_active:
                self.active = self.probes.index(pr)
                self._write_view()
            self.win()
            return True
        if self._all_probes_done():
            self.end_run("short")
            return True
        if is_active:
            # the active probe docked: hand control to the next one
            nxt = self._next_probe_to_activate()
            if nxt is not None:
                self._set_active(nxt)
                self.message = (f"Docked {self.docked}/{self.probe_par} - "
                                f"probe {nxt + 1} is on its pad, aim it.")
                self.sync_ui()
        return False

    def _on_probe_lost(self, reason, detail="", pr=None):
        """A probe crashed, drifted off or timed out (the active one
        by default). Either ends the run (nothing left to fly and
        not enough docked) or hands control to the next probe.
        Returns True when the level is over."""
        if pr is None:
            pr = self.probes[self.active]
        is_active = pr is self.probes[self.active]
        if is_active:
            self._read_view()
        if reason == "crash":
            # the crash burst and the planet to exclude from the
            # flyby count, even when the run goes on with the next
            # probe (the "X" marker only shows on a full run end)
            for i, p in enumerate(self.planets):
                if planet_crashed(pr["x"], pr["y"], p):
                    self.crash_idx = i
                    break
            self.spawn_particles(pr["x"], pr["y"], "danger", 14,
                                 speed=110.0, life=0.6)
        pr["state"] = "lost"
        if self._all_probes_done() and self.docked < self.probe_par:
            # nothing left to fly and not enough docked: the run ends
            if not is_active:
                self.active = self.probes.index(pr)
                self._write_view()
            self.end_run(reason, detail)
            return True
        if is_active:
            nxt = self._next_probe_to_activate()
            if nxt is not None:
                self._set_active(nxt)
                self.message = (f"Probe lost - probe {nxt + 1} is on "
                                f"its pad, aim it.")
                self.sync_ui()
        return False

    def check_events(self):
        for i, p in enumerate(self.planets):
            d = planet_surface_dist(self.x, self.y, p)
            if d < self.flyby_min[i]:
                self.flyby_min[i] = d
            if d <= FLYBY_RANGE and i not in self.flyby_flagged \
                    and self.state == "fly":
                self.flyby_flagged.add(i)
                self.beeper.flyby()
                self.message = "Close flyby! Skimmed a planet."
        outcome, info = self._probe_hit(self.x, self.y)
        if outcome == "crash":
            self._on_probe_lost("crash", info)
            return
        if outcome == "dock":
            self._on_probe_docked(info)
            return
        if outcome == "lost":
            self._on_probe_lost("lost")
            return
        self._collect_pickups(self.x, self.y)

    def count_flybys(self):
        n = sum(1 for m in self.flyby_min if m <= FLYBY_RANGE)
        if self.crash_idx is not None and \
                self.flyby_min[self.crash_idx] <= FLYBY_RANGE:
            n -= 1   # the planet you hit doesn't count as a flyby
        return max(0, n)

    def stars_for(self, burns_used):
        if burns_used <= self.lv["par"]:
            return 3
        if burns_used <= self.lv["par"] + 1:
            return 2
        return 1

    def win(self):
        self.state = "won"
        stars = self.stars_for(self.burns_used)
        self.flybys_done = self.count_flybys()
        # the gold burst goes off at the dock this probe landed in
        dock_idx = self.probes[self.active]["dock_idx"]
        if dock_idx is None:
            dock_idx = 0
        dx, dy = mover_at(self.target_specs[dock_idx], self.clock)
        self.spawn_particles(dx, dy, "gold", 16, speed=100.0,
                             life=0.6)
        # Session levels (Random / playtest) vanish when the game
        # closes, so their results must not be saved: records are
        # keyed by level index, and a saved record at a session
        # index would be inherited by whatever custom level later
        # takes that slot - a Random run's 3 stars and 5 cores
        # showing up on a brand-new custom level ("5/0 cores").
        persistent = self.level_i < len(LEVELS) + len(self.save["custom"])
        if persistent:
            key = str(self.level_i)
            self.save["stars"][key] = max(stars,
                                           self.save["stars"].get(key, 0))
        if self.is_campaign():
            self.save["unlocked"] = max(
                self.save["unlocked"],
                min(self.level_i + 1, len(LEVELS) - 1))
        new_core_best = self.record_cores() if persistent else False
        new_flyby_best = self.record_flybys() if persistent else False
        new_time_best = self.record_time() if persistent else False
        if persistent:
            self.record_ghost(stars)
        # Orbytes: campaign missions pay by stars and mission block -
        # customs and Random/session levels pay nothing.
        orbytes_earned = 0
        if self.is_campaign():
            orbytes_earned = orbytes_for_win(self.level_i, stars)
            self.save["orbytes"] = int(self.save.get("orbytes", 0)) \
                + orbytes_earned
        self._bump_stat("wins")
        if orbytes_earned:
            self._bump_stat("orbytes_earned", orbytes_earned)
        new_achievements = self.check_achievements() \
            if self.is_campaign() else []
        self.store_save()
        self.beeper.win()
        got = sum(1 for (_x, _y, g) in self.cores if g)
        title = "Clean docking" if self.burns_used <= self.lv["par"] else "Docked"
        text = (f"Docked in {self.burns_used} burn"
                f"{'' if self.burns_used == 1 else 's'} "
                f"(par {self.lv['par']}) in {self.flight_time:.1f}s · "
                f"Cores {got}/{len(self.cores)} · Flybys {self.flybys_done}")
        if len(self.probes) > 1:
            mode_txt = "All at once" if self.probe_mode == PROBE_MODE_SIM \
                else "One at a time"
            text += (f" · Probes {len(self.probes)} · "
                     f"Docked {self.docked}/{self.probe_par} · {mode_txt}")
        if got == len(self.cores) and self.cores:
            text += " - every core collected."
        elif new_core_best and got:
            text += " New best cores for this mission!"
        if new_flyby_best and self.flybys_done:
            text += " New best flybys!"
        if persistent:
            best = self.save["times"].get(str(self.level_i))
            if new_time_best:
                text += " New best time!"
            elif best is not None:
                text += f" Best {float(best):.1f}s."
        if orbytes_earned:
            text += (f" +{orbytes_earned} orbytes "
                     f"(total {self.save['orbytes']}).")
        for _key, title in new_achievements:
            text += f" Achievement unlocked: {title}!"
        total_stars, max_stars, total_cores, max_cores = \
            self.campaign_totals()
        if total_stars == max_stars and total_cores == max_cores:
            text += " CAMPAIGN COMPLETE - every star and every core!"
        if self.is_campaign() and self.level_i == len(LEVELS) - 1:
            text += " That was the final mission - replay any mission to chase 3 stars."
        nxt = self.level_i + 1
        show_next = nxt < len(self.all_levels()) and \
            (nxt >= len(LEVELS) or nxt <= self.save["unlocked"])
        self.show_overlay(f"Docked · Mission {self.level_i + 1} complete",
                          title, "★" * stars + "☆" * (3 - stars), text,
                          show_next=show_next)
        self.sync_ui()
        if self.save["settings"].get("auto_advance", False) and show_next:
            lvl = self.level_i
            self.root.after(1500, lambda: self._auto_advance(lvl))

    def check_achievements(self):
        """Unlock campaign achievements earned by this win. Returns
        a list of (key, title) newly unlocked."""
        got = self.save.setdefault("achievements", {})
        new = []

        def grant(key):
            if key not in got:
                got[key] = True
                new.append((key, ACHIEVEMENT_TITLES[key]))

        if self.burns_used < self.lv["par"]:
            grant("under_par")
        if self.flybys_done >= 3:
            grant("triple_flyby")
        stars = self.save["stars"]
        for ch in range(6):
            lo, hi = ch * 10, ch * 10 + 10
            if all(int(stars.get(str(i), 0)) == 3
                   for i in range(lo, hi)):
                grant(f"chapter_{ch + 1}")
        if all(int(stars.get(str(i), 0)) >= 1
               for i in range(len(LEVELS))):
            grant("campaign")
        return new

    def _owned_color(self, color_key, owned_key):
        """An equipped shop color: the saved hex when it is the
        free default gold or a color in the owned list, else the
        default - an unowned color (a hand-edited save) never
        equips, the same rule probe_shape already had."""
        col = self.save.get(color_key, COLORS["probe"])
        if col == COLORS["probe"]:
            return col
        owned = self.save.get(owned_key, [])
        if isinstance(owned, (list, tuple, set)) and any(
                PROBE_COLOR_HEX.get(name) == col
                for name in owned if isinstance(name, str)):
            return col
        return COLORS["probe"]

    def probe_color(self):
        """The probe's current color: the bought color from the
        shop, or the default gold."""
        return self._owned_color("probe_color", "colors")

    def trail_color(self):
        """The flight trail's current color: the bought color from
        the shop, or the default gold."""
        return self._owned_color("trail_color", "trail_colors")

    def particle_color(self):
        """The burst particles' current color: the bought color
        from the shop, or the default gold."""
        return self._owned_color("particle_color", "particle_colors")

    def _apply_probe_color(self):
        """Repaint the probe and the aim line after a shop change."""
        col = self.probe_color()
        try:
            self.canvas.itemconfig(self.it_probe, fill=col)
            self.canvas.itemconfig(self.it_aim, fill=col)
        except Exception:
            pass

    def probe_shape(self):
        """The probe's current shape: the bought shape from the
        shop, or the default Circle. An unowned shape (a
        hand-edited save) reads as Circle."""
        name = self.save.get("probe_shape", "Circle")
        if name in PROBE_SHAPES and (name == "Circle" or name in
                                      self.save.get("probe_shapes", [])):
            return name
        return "Circle"

    def _apply_probe_shape(self):
        """Rebuild the probe canvas item after a shop change (an
        oval and a polygon are different item types, so the item
        is recreated, not reconfigured)."""
        try:
            self._create_probe_item()
        except Exception:
            pass

    def _create_probe_item(self):
        """(Re)create the probe canvas item in the current shape:
        a true oval for Circle, a polygon for the others. The
        item is positioned by draw_frame every tick. The ghost
        needs nothing here: it is a path line, not a probe."""
        c = self.canvas
        X = self.X
        old = getattr(self, "it_probe", None)
        if old is not None:
            try:
                c.delete(old)
            except tk.TclError:
                pass
        col = self.probe_color()
        if self.probe_shape() == "Circle":
            self.it_probe = c.create_oval(
                X(self.x - 6), X(self.y - 6),
                X(self.x + 6), X(self.y + 6),
                fill=col, outline="#fff3c4")
        else:
            self._update_probe_facing()
            pts = probe_shape_points(self.probe_shape(), self.x, self.y,
                                     angle_deg=self._probe_facing)
            self.it_probe = c.create_polygon(
                *[X(v) for v in pts], fill=col, outline="#fff3c4")

    def _aimed_burn_dir(self, mx, my):
        """Direction (degrees) the dotted burn preview leaves the
        probe, or None when it has no meaningful direction. The
        preview starts from the post-burn velocity (current
        velocity + burn thrust) and simulates ahead, so its first
        segment is one physics step from here, gravity included -
        that is the line the player sees, and the tip must match
        it. The burn aim and the path differ whenever the probe
        is already moving or gravity bends it (the screenshot:
        aim -70 deg, path +6 deg), so facing the aim would point
        the shape at the thrust, not at where the probe is about
        to go. One step at the preview's own dt (1/60 s) over the
        planet snapshot one preview step ahead of the clock - the
        same quantities predict_path starts from - so the tip
        agrees with the drawn line even close to a planet, where
        a single gravity step already bends it. Wormholes are not
        folded in: a probe sitting on a mouth warps on the next
        tick, so the preview's first segment is unaffected in
        practice. Below FACING_BURN_MIN_SPEED the direction is
        meaningless - a burn that leaves the probe effectively
        stopped has no trajectory to point at - so the old facing
        stands (a drag point within 6 px of the probe is
        meaningless too, handled by the caller)."""
        dvx, dvy = self.burn_dv(mx, my)
        vx, vy = self.vx + dvx, self.vy + dvy
        specs = getattr(self, "specs", None)
        if specs is not None:
            planets = planet_snapshot(specs, self.clock + 1.0 / 60.0)
        else:
            planets = getattr(self, "planets", ())
        ax, ay = gravity_at(self.x, self.y, planets)
        vx += ax / 60.0
        vy += ay / 60.0
        if math.hypot(vx, vy) <= FACING_BURN_MIN_SPEED:
            return None
        return math.degrees(math.atan2(vy, vx))

    def _update_probe_facing(self):
        """Refresh the shaped probe's facing, in screen coords
        (0 = right, positive = clockwise on screen): the velocity
        direction in flight, the aim direction on the pad. While a
        correction burn is aimed in flight, though, the probe faces
        the direction the dotted preview leaves it - the predicted
        post-burn trajectory (see _aimed_burn_dir) - not the burn
        aim itself: the aim and the path differ whenever the probe
        is already moving or gravity bends it, and the player
        watches the path, not the thrust. The drag point while the
        mouse is held, or the stored burn aim after the drag is
        released - the burn stays armed until Space fires it, R
        resets, or the level reloads, so the shape keeps pointing
        down the previewed path. On the pad there is no velocity
        and no preview, so the probe still faces the launch aim
        there. Below FACING_MIN_SPEED the last facing holds, so
        the shape never jitters or flips when the probe nearly
        stops, while paused, or after a win; won/ended hold too
        (velocity is frozen there). The aimed burn still wins over
        the hold, because an aimed burn is a deliberate direction,
        not noise. Only the active probe wears a shape, and self.vx /
        self.vy / self.angle_deg are always the active probe's, so
        the facing follows it through Tab switches and burns."""
        facing = getattr(self, "_probe_facing", 0.0)
        if self.state == "fly":
            aim = self.drag if self.drag is not None else self.burn_aim
            if aim is not None:
                dx, dy = aim[0] - self.x, aim[1] - self.y
                if math.hypot(dx, dy) >= 6.0:
                    pd = self._aimed_burn_dir(aim[0], aim[1])
                    if pd is not None:
                        facing = pd
            elif math.hypot(self.vx, self.vy) > FACING_MIN_SPEED:
                facing = math.degrees(math.atan2(self.vy, self.vx))
        elif self.state == "aim":
            facing = self.angle_deg
        self._probe_facing = facing

    def _probe_item_coords(self, x, y):
        """Canvas coords for the probe item at (x, y): the oval's
        bounding box for Circle, the polygon points otherwise -
        both in field coords, for draw_frame's PTS(). The polygon
        is rotated to the probe's current facing (see
        _update_probe_facing); Circle has no orientation."""
        if self.probe_shape() == "Circle":
            return [x - 6, y - 6, x + 6, y + 6]
        self._update_probe_facing()
        return probe_shape_points(self.probe_shape(), x, y,
                                  angle_deg=self._probe_facing)

    def _particle_shades(self, family):
        """Shades for a burst-particle family. Danger stays red, and
        every other burst - engine exhaust included - wears the
        chosen particle color (rebuilt only when it changes). The
        probe color tints the probe body and the aim line, never
        the particles."""
        if family == "danger":
            return PARTICLE_SHADES["danger"]
        col = self.particle_color()
        if getattr(self, "_particle_col", None) != col:
            self._particle_col = col
            self._particle_shades_cache = [
                _blend(col, COLORS["bg"], f)
                for f in (0.0, 0.35, 0.65, 0.88)]
        return self._particle_shades_cache

    def _apply_trail_color(self):
        """Repaint the live flight trail after a shop change."""
        try:
            self.canvas.itemconfig(self.it_trail,
                                   fill=self.trail_color())
            for item in getattr(self, "it_other_trails", []):
                self.canvas.itemconfig(item, fill=self.trail_color())
        except Exception:
            pass

    def _apply_particle_color(self):
        """Drop the cached particle shades so the next burst uses
        the newly chosen color (bursts are spawned per event)."""
        self._particle_col = None

    def _auto_advance(self, level):
        """Jump to the next mission after a win, if the player is
        still looking at that win screen (no manual move since)."""
        try:
            if self.state == "won" and self.mode == "play" \
                    and self.level_i == level:
                self.goto(level + 1)
        except tk.TclError:
            pass   # the window closed in the meantime

    def end_run(self, reason, detail=""):
        self.state = "ended"
        self.end_reason = reason
        self.end_detail = detail
        key = {"crash": "crashes", "lost": "lost",
               "timeout": "timeouts", "short": "lost"}.get(reason)
        if key:
            self._bump_stat(key)
        self.store_save()
        self.flybys_done = self.count_flybys()
        self.beeper.lose()
        titles = {"crash": f"Crashed into {detail}" if detail else "Crashed",
                  "lost": "Lost in deep space",
                  "timeout": "Out of time",
                  "short": "Not enough probes docked"}
        hints = {"crash": "The surface is not a landing pad. Bend around it. U undoes the last burn.",
                 "lost": "The probe drifted beyond recovery. R to retry, U to undo.",
                 "timeout": f"Flights end after {self.time_limit:.0f} seconds. "
                            "Find a shorter line.",
                 "short": f"Docked {self.docked}/{self.probe_par} - all "
                          "probes are done. R to retry, U to undo."}
        text = hints.get(reason, "")
        if self.flybys_done:
            text += f" Flybys this run: {self.flybys_done}."
        self.show_overlay("Run ended", titles.get(reason, "Run ended"), "",
                          text, show_next=False)
        self.sync_ui()

    def show_overlay(self, kicker, title, stars, text, show_next):
        self.ov_kicker.config(text=kicker)
        self.ov_title.config(text=title)
        self.ov_stars.config(text=stars)
        self.ov_text.config(text=text)
        if show_next:
            self.ov_next.pack(side="left", padx=4)
        else:
            self.ov_next.pack_forget()
        self.overlay.place(relx=0.5, rely=0.5, anchor="center")

    # ---------------- HUD ----------------
    def sync_ui(self):
        lv = self.lv
        total = len(self.all_levels())
        best = self.save["stars"].get(str(self.level_i), 0)
        best_txt = f" · Best: {'★' * best}" if best else ""
        if lv["cores"]:
            core_best = int(self.save["cores"].get(str(self.level_i), 0))
            best_txt += f" · Best cores: {core_best}/{len(lv['cores'])}"
        best_time = self.save.get("times", {}).get(str(self.level_i))
        if best_time is not None:
            best_txt += f" · Best time: {float(best_time):.1f}s"
        t_stars, t_max, t_cores, t_cmax = self.campaign_totals()
        # multi-probe: show the mode and the progress so the player
        # knows which flight model the level uses (only when there
        # is more than one probe to fly)
        probe_txt = ""
        if len(self.probes) > 1:
            mode_txt = "All at once" if self.probe_mode == PROBE_MODE_SIM \
                else "One at a time"
            probe_txt = (f" · Probes {len(self.probes)} · "
                         f"Docked {self.docked}/{self.probe_par} · "
                         f"{mode_txt}")
        intro_txt = " · Intro (half orbytes)" \
            if lv.get("intro") else ""
        self.hud1.config(
            # the intro tag sits right after the mission name, ahead
            # of the best records: at big text sizes the header is
            # longer than the window, and the tag used to be the part
            # that got cut off (with the wraplength above, the
            # records wrap to a second line instead)
            text=f"Mission {self.level_i + 1} of {total} — "
                 f"{lv['name']}{intro_txt}{best_txt}{probe_txt}")
        self.hud2.config(text="  " + self.message)
        # the burn pips are the ACTIVE probe's own budget (each
        # probe gets burns_cap burns; the star rating uses the
        # cumulative total instead)
        active_burns = self.probes[self.active]["burns"] \
            if getattr(self, "probes", None) else self.burns_used
        left = self.burns_cap - active_burns
        pips = "●" * active_burns + "○" * left
        got = sum(1 for (_x, _y, g) in self.cores if g)
        fgot = sum(1 for (_x, _y, g) in self.fuel if g)
        speed = math.hypot(self.vx, self.vy) if self.state == "fly" else 0.0
        phase = {"aim": "Aiming", "fly": "In flight",
                 "won": "Docked", "ended": "Run ended"}[self.state]
        if self.paused:
            phase = "Paused"
        stats_text = (
            f"  Par {lv['par']}   Burns {pips} ({left} left)   "
            f"Cores {got}/{len(self.cores)}   "
            f"{f'Fuel {fgot}/{len(self.fuel)}   ' if self.fuel else ''}"
            f"Flybys {self.count_flybys()}   "
            f"Time {self.flight_time:.1f}s   Speed {speed:.0f}   {phase}   "
            f"·   Campaign ★{t_stars}/{t_max} · Cores {t_cores}/{t_cmax}   "
            f"·   Orbytes {int(self.save.get('orbytes', 0))}")
        self.stats.config(text=stats_text)
        self.pager_label.config(
            text=f"Level {self.level_i + 1} — {lv['name']}"
                 f"{' · Intro' if lv.get('intro') else ''}")
        self.pager_prev.config(
            state="normal" if self.level_i > 0 else "disabled")
        nxt = self.level_i + 1
        can_next = nxt < total and \
            (nxt >= len(LEVELS) or nxt <= self.save["unlocked"])
        self.pager_next.config(state="normal" if can_next else "disabled")
        is_saved_custom = len(LEVELS) <= self.level_i < \
            len(LEVELS) + len(self.save["custom"])
        self.bar_btns["Delete level (+100 orbytes)"].config(
            state="normal" if is_saved_custom else "disabled")
        # the editor is only for your own levels: on a campaign
        # mission the button stays greyed out, so opening the
        # editor can never silently turn a mission into a copy.
        # Custom and session levels (a playtest, a Random mission)
        # keep it, so a playtest can still return to the editor.
        self.bar_btns["Editor"].config(
            state="normal" if self.level_i >= len(LEVELS) else "disabled")
        # My levels stays greyed out until the whole default
        # campaign is docked - the campaign is the key to the
        # workshop. sync_ui runs on every win, so the button
        # lights up the moment the last mission is finished.
        self.bar_btns["My levels"].config(
            state="normal" if self.campaign_done() else "disabled")
        self.bar_btns["Clear ghost"].config(
            state="normal"
            if str(self.level_i) in self.save["ghost"] else "disabled")
        # A header that wraps to two lines (big text + long mission
        # name + full best records) makes the window taller: keep
        # the window hugging its contents so the bottom rows are
        # never pushed out of view when the header grows mid-session
        # (a win adds best records). Grow-only: the window never
        # shrinks back on a shorter header, so paging between
        # missions does not bounce its height. Only checked when
        # the header text actually changed - sync_ui runs every few
        # ticks during a flight, and the header does not change
        # there. The stats readout gets the same check on a length
        # change: it wraps at the same width, and its text grows
        # mid-flight (flybys, time, speed digits), which can add a
        # line and push the bottom rows out of view the same way.
        # The message line gets the same check: a long message
        # wraps to two lines the same way. Length is a sufficient
        # trigger because the font is Consolas (monospace): at a
        # fixed width, the wrap depends only on how many
        # characters there are.
        refit = False
        hud_text = self.hud1.cget("text")
        if hud_text != getattr(self, "_hud1_text", None):
            self._hud1_text = hud_text
            refit = True
        if len(stats_text) != getattr(self, "_stats_text_len", None):
            self._stats_text_len = len(stats_text)
            refit = True
        msg_text = self.hud2.cget("text")
        if len(msg_text) != getattr(self, "_msg_text_len", None):
            self._msg_text_len = len(msg_text)
            refit = True
        if refit:
            self.root.update_idletasks()
            if self.root.winfo_reqheight() > self.root.winfo_height():
                # Grow only within what fits on screen: at the
                # fitting max a wrap (header, stats, or message
                # gaining a line) could otherwise push the window
                # taller than the work area, and nothing re-clamps
                # afterwards.
                if self._window_fits():
                    self._fit_window()

    # ---------------- drawing ----------------
    def draw_static(self):
        c = self.canvas
        c.delete("all")
        # The wipe takes the ghost lines with it, so drop the ghost
        # cache too: _draw_ghost skips rebuilding when the key
        # matches, and a stale key after a reset (R) left the ghost
        # invisible until a new best run changed the saved ghost.
        self._ghost_key = None
        self.ghost_items = []
        self.it_static_barriers = []
        if getattr(self, "_probe_no_draw", False):
            # Fit probe (see _rebuild_ui): only the laid-out
            # size is being measured, so skip the drawing. The
            # caller finishes with a full rebuild at the chosen
            # scale, so the game is never left undrawn.
            return
        X = self.X
        # The pad and the dock are drawn as dynamic items (they can
        # move on orbits and paths now) - only static barriers stay
        # here. Moving walls are dynamic items too, repositioned
        # every frame. Barriers are solid walls: a flat fill (no
        # outline - an erased barrier is several overlapping pieces,
        # and outlines would draw seams across its interior).
        self._static_barrier_entries = []
        for entry in self.barriers:
            if _barrier_moves(entry):
                continue
            poly = _barrier_poly(entry)
            self.it_static_barriers.append(c.create_polygon(
                *[X(v) for q in poly for v in q],
                fill=BARRIER_FILL, outline="", tags="static"))
            self._static_barrier_entries.append(entry)

    def _create_dyn_items(self):
        """Create the moving canvas items ONCE per level. Flicker fix:
        the old code deleted and recreated every item 60 times a
        second, which strobes on Windows. Persistent items are only
        ever moved / shown / hidden - never recreated."""
        if getattr(self, "_probe_no_draw", False):
            # Fit probe (see _rebuild_ui): skip the canvas
            # drawing, but leave every item attribute the rest of
            # the code expects in place, empty - nothing reads
            # them during a probe (no tick runs while the window
            # is hidden), and the final full rebuild fills them.
            self.it_stars_far = []
            self.it_stars_near = []
            self._lit = []
            self._twinkle_dirty = False
            self.it_grid = []
            self.it_routes = []
            self.it_barriers = []
            self.it_barrier_labels = []
            self.it_pads = []
            self.it_docks = []
            self.it_pad = {}
            self.it_dock = {}
            self.it_planets = []
            self.it_worms = []
            self.it_trail = None
            self.it_other_trails = []
            self.it_predicts = []
            self.it_aim = None
            self.it_burn = None
            self.it_cores = []
            self.it_core_nums = []
            self.it_fuel = []
            self.it_particles = []
            self.it_probe = None
            self.it_other_probes = []
            self.it_crash = None
            self.it_paused = None
            return
        c = self.canvas
        X = self.X
        # Create settings-driven items already in the state their
        # setting wants: creating them visible and hiding them in the
        # next draw_frame flashed the grid / routes / labels for a
        # frame on every reset (R).
        grid_state = "normal" \
            if self.save["settings"].get("grid", False) else "hidden"
        routes_state = "normal" \
            if self.save["settings"].get("orbit_paths", True) else "hidden"
        labels_state = "normal" \
            if self.save["settings"].get("labels", True) else "hidden"
        self.it_stars_far = []
        for (sx, sy, sr, col) in self.stars_far:
            self.it_stars_far.append(c.create_oval(
                X(sx - sr), X(sy - sr), X(sx + sr), X(sy + sr),
                fill=col, outline=""))
        self.it_stars_near = []
        for (sx, sy, sr, col) in self.stars_near:
            self.it_stars_near.append(c.create_oval(
                X(sx - sr), X(sy - sr), X(sx + sr), X(sy + sr),
                fill=col, outline=""))
        self._lit = []
        self._twinkle_dirty = False
        # faint coordinate grid (setting) - lines every 120 px with
        # small numbers along the top and left edges
        self.it_grid = []
        for gx in range(120, WIDTH, 120):
            self.it_grid.append(c.create_line(
                X(gx), X(0), X(gx), X(HEIGHT), fill="#16213c", width=1,
                state=grid_state))
            self.it_grid.append(c.create_text(
                X(gx), X(10), text=str(gx), fill=COLORS["dim"],
                font=("Consolas", self.FS(9)), state=grid_state))
        for gy in range(120, HEIGHT, 120):
            self.it_grid.append(c.create_line(
                X(0), X(gy), X(WIDTH), X(gy), fill="#16213c", width=1,
                state=grid_state))
            self.it_grid.append(c.create_text(
                X(10), X(gy), text=str(gy), fill=COLORS["dim"],
                font=("Consolas", self.FS(9)), state=grid_state))
        # orbit circles and patrol routes (setting) - static per level,
        # drawn under the planets. The pad and the dock get theirs too
        # when they move.
        self.it_routes = []
        for sp in self.specs:
            if sp.get("orbit"):
                orb = sp["orbit"]
                self.it_routes.append(c.create_oval(
                    X(orb["cx"] - orb["radius"]),
                    X(orb["cy"] - orb["radius"]),
                    X(orb["cx"] + orb["radius"]),
                    X(orb["cy"] + orb["radius"]),
                    outline="#3a5a8c", width=1, dash=(4, 4),
                    state=routes_state))
            elif sp.get("path"):
                pts = sp["path"]["pts"]
                if len(pts) >= 2:
                    route = pts + [pts[0]] if sp["path"].get("loop") \
                        else pts
                    self.it_routes.append(c.create_line(
                        *[X(v) for q in route for v in q],
                        fill="#3a5a8c", width=1, dash=(4, 4),
                        state=routes_state))
        for mv in (self.start_spec, self.target_spec):
            if mv.get("orbit"):
                orb = mv["orbit"]
                self.it_routes.append(c.create_oval(
                    X(orb["cx"] - orb["radius"]),
                    X(orb["cy"] - orb["radius"]),
                    X(orb["cx"] + orb["radius"]),
                    X(orb["cy"] + orb["radius"]),
                    outline="#3a5a8c", width=1, dash=(4, 4),
                    state=routes_state))
            elif mv.get("path"):
                pts = mv["path"]["pts"]
                if len(pts) >= 2:
                    route = pts + [pts[0]] if mv["path"].get("loop") \
                        else pts
                    self.it_routes.append(c.create_line(
                        *[X(v) for q in route for v in q],
                        fill="#3a5a8c", width=1, dash=(4, 4),
                        state=routes_state))
        # moving barriers: one polygon item each, repositioned every
        # frame, plus their orbit circles / patrol routes
        self.it_barriers = []
        for entry in self.barriers:
            if not _barrier_moves(entry):
                continue
            poly = barrier_poly_at(entry, 0.0)
            self.it_barriers.append(c.create_polygon(
                *[X(v) for q in poly for v in q],
                fill=BARRIER_FILL, outline=""))
            if entry.get("orbit"):
                orb = entry["orbit"]
                self.it_routes.append(c.create_oval(
                    X(orb["cx"] - orb["radius"]),
                    X(orb["cy"] - orb["radius"]),
                    X(orb["cx"] + orb["radius"]),
                    X(orb["cy"] + orb["radius"]),
                    outline="#3a5a8c", width=1, dash=(4, 4),
                    state=routes_state))
            elif entry.get("path"):
                pts = entry["path"]["pts"]
                if len(pts) >= 2:
                    route = pts + [pts[0]] if entry["path"].get("loop") \
                        else pts
                    self.it_routes.append(c.create_line(
                        *[X(v) for q in route for v in q],
                        fill="#3a5a8c", width=1, dash=(4, 4),
                        state=routes_state))
        # every barrier gets a label item at its centroid (static
        # ones never move, but the same per-frame update drives
        # them); an unlabeled barrier gets an empty text item so
        # the list stays parallel to self.barriers
        self.it_barrier_labels = []
        for entry in self.barriers:
            poly = barrier_poly_at(entry, 0.0)
            cx, cy = barrier_centroid(poly)
            lab = entry.get("label") if isinstance(entry, dict) else ""
            self.it_barrier_labels.append(c.create_text(
                X(cx), X(cy), text=lab, fill=COLORS["dim"],
                font=("Consolas", self.FS(9)), state=labels_state))
        # the pads and the docks (dynamic: they can move) - one
        # item set per pad / dock, so a multi-pad level draws them all
        self.it_pads = []
        for i, spec in enumerate(self.start_specs):
            self.it_pads.append({
                "ring": c.create_oval(0, 0, 0, 0, outline=COLORS["dim"],
                                      width=2),
                "label": c.create_text(
                    0, 0, text="PAD" if len(self.start_specs) == 1
                    else f"PAD {i + 1}", fill=COLORS["dim"],
                    font=("Consolas", self.FS(9)))})
        self.it_docks = []
        for i, spec in enumerate(self.target_specs):
            self.it_docks.append({
                "ring": c.create_oval(0, 0, 0, 0,
                                      outline=COLORS["station"], width=3),
                "dot": c.create_oval(0, 0, 0, 0, fill=COLORS["station"],
                                     outline=""),
                "label": c.create_text(
                    0, 0, text="DOCK" if len(self.target_specs) == 1
                    else f"DOCK {i + 1}", fill=COLORS["station"],
                    font=("Consolas", self.FS(9)))})
        # keep the old single names as the first pad / dock (older
        # code and tests read them)
        self.it_pad = self.it_pads[0]
        self.it_dock = self.it_docks[0]
        self.it_planets = []
        for (px, py, r, _mu, color, label, shape) in self.planets:
            if shape:
                # a custom-shaped planet is a polygon; its gravity
                # well is the same shape scaled up, like the ring
                # around a round planet
                well_pts = _scaled_poly(shape, px, py, 1.7)
                if _mu < 0:   # repulsor: dashed orange push-ring
                    well = c.create_polygon(
                        *[X(v) for q in well_pts for v in q],
                        outline="#ff9a3c", width=2, dash=(4, 3), fill="")
                    body = c.create_polygon(
                        *[X(v) for q in shape for v in q],
                        fill=color, outline="#ffd9a8", width=1)
                else:
                    well = c.create_polygon(
                        *[X(v) for q in well_pts for v in q],
                        outline="#16294d", width=1, fill="")
                    body = c.create_polygon(
                        *[X(v) for q in shape for v in q],
                        fill=color, outline="#cdd8ff", width=1)
            elif _mu < 0:   # repulsor: dashed orange push-ring, warm outline
                well = c.create_oval(X(px - r * 1.7), X(py - r * 1.7),
                                     X(px + r * 1.7), X(py + r * 1.7),
                                     outline="#ff9a3c", width=2, dash=(4, 3))
                body = c.create_oval(X(px - r), X(py - r), X(px + r),
                                     X(py + r), fill=color,
                                     outline="#ffd9a8", width=1)
            else:
                well = c.create_oval(X(px - r * 1.7), X(py - r * 1.7),
                                     X(px + r * 1.7), X(py + r * 1.7),
                                     outline="#16294d", width=1)
                body = c.create_oval(X(px - r), X(py - r), X(px + r),
                                     X(py + r), fill=color,
                                     outline="#cdd8ff", width=1)
            hi = c.create_oval(X(px - r * 0.35), X(py - r * 0.35),
                               X(px + r * 0.35), X(py + r * 0.35),
                               fill="#ffffff", outline="", stipple="gray25")
            lab = c.create_text(X(px), X(py + r + 14), text=label,
                                fill=COLORS["dim"],
                                font=("Consolas", self.FS(9)),
                                state=labels_state)
            self.it_planets.append({"well": well, "body": body, "hi": hi,
                                    "label": lab})
        self.it_worms = []
        for (ax, ay, bx, by) in wormholes_at(self.wormholes, 0.0):
            pair = []
            for (wx, wy) in ((ax, ay), (bx, by)):
                ring = c.create_oval(X(wx - 20), X(wy - 20), X(wx + 20),
                                     X(wy + 20), outline=COLORS["warp"],
                                     width=2)
                dot = c.create_oval(X(wx - 4), X(wy - 4), X(wx + 4),
                                    X(wy + 4), fill=COLORS["warp"],
                                    outline="")
                pair.append((ring, dot))
            self.it_worms.append(pair)
        self.it_trail = c.create_line(0, 0, 0, 0, fill=self.trail_color(),
                                      width=2, state="hidden")
        # one trail line per other probe, so a flying probe the
        # player is not controlling still leaves a visible trail
        # (before this only the active probe's trail was drawn, and
        # the rest of the fleet flew as bare dots)
        self.it_other_trails = []
        for _ in self.probes:
            self.it_other_trails.append(c.create_line(
                0, 0, 0, 0, fill=self.trail_color(), width=2,
                state="hidden"))
        # the preview is one dashed line per segment, so a wormhole
        # jump stays a gap instead of a streak - a single line could
        # only show the longest segment, which is why the preview
        # vanished past a wormhole. 8 pairs max, so 10 lines cover
        # every warp the preview can make.
        self.it_predicts = []
        for _ in range(10):
            self.it_predicts.append(c.create_line(
                0, 0, 0, 0, fill=COLORS["predict"], width=2,
                dash=(2, 3), state="hidden"))
        self.it_aim = c.create_line(0, 0, 0, 0, fill=self.probe_color(),
                                    width=2, arrow="last", state="hidden")
        self.it_burn = c.create_line(0, 0, 0, 0, fill=COLORS["core"],
                                     width=2, arrow="last", state="hidden")
        self.it_cores = []
        for i, (cx, cy, _got) in enumerate(self.cores):
            cs = core_r(self.core_specs[i]) / CORE_RADIUS
            pts = rotate_poly(
                [[cx, cy - 8 * cs], [cx + 6 * cs, cy],
                 [cx, cy + 8 * cs], [cx - 6 * cs, cy]],
                cx, cy, _pickup_rotation(self.core_specs[i]))
            self.it_cores.append(c.create_polygon(
                *[X(v) for pt in pts for v in pt],
                fill=COLORS["core"], outline=""))
        # numbered cores: the order number sits on the diamond of
        # a gated core only (every core when core_order is set,
        # otherwise just the numbered ones)
        self.it_core_nums = []
        for i, (cx, cy, _got) in enumerate(self.cores):
            self.it_core_nums.append(c.create_text(
                X(cx), X(cy),
                text=str(self._core_numbers.get(i, "")),
                fill="#0b1020",
                font=("Consolas", self.FS(8), "bold"), state="hidden"))
        # fuel canisters: amber squares (cores are teal diamonds)
        self.it_fuel = []
        for i, (fx, fy, _got) in enumerate(self.fuel):
            angle = _pickup_rotation(self.fuel_specs[i])
            ring_pts = rotate_poly(
                [[fx - 8, fy - 8], [fx + 8, fy - 8],
                 [fx + 8, fy + 8], [fx - 8, fy + 8]], fx, fy, angle)
            dot_pts = rotate_poly(
                [[fx - 3, fy - 3], [fx + 3, fy - 3],
                 [fx + 3, fy + 3], [fx - 3, fy + 3]], fx, fy, angle)
            ring = c.create_polygon(*[X(v) for pt in ring_pts for v in pt],
                                    fill="", outline="#ff9a3c", width=2)
            dot = c.create_polygon(*[X(v) for pt in dot_pts for v in pt],
                                   fill="#ff9a3c", outline="")
            self.it_fuel.append((ring, dot))
        self.it_particles = []
        for _ in range(48):
            self.it_particles.append(c.create_oval(
                0, 0, 0, 0, fill="", outline="", state="hidden"))
        self._create_probe_item()
        # the other probes (multi-probe levels): small dots so the
        # player can see where the rest of the fleet is - one per
        # probe, the active one stays hidden (it is the full-size
        # probe above)
        self.it_other_probes = []
        for _ in self.probes:
            self.it_other_probes.append(c.create_oval(
                0, 0, 0, 0, fill=self.probe_color(), outline="#fff3c4",
                state="hidden"))
        self.it_crash = c.create_text(X(self.x), X(self.y), text="X",
                                      fill=COLORS["danger"],
                                      font=("Consolas", self.FS(20), "bold"),
                                      state="hidden")
        self.it_paused = c.create_text(X(WIDTH / 2), X(40), text="PAUSED",
                                       fill=COLORS["text"],
                                       font=("Consolas", self.FS(18), "bold"),
                                       state="hidden")

    def _show(self, item, points=None, **kw):
        if points is not None:
            self.canvas.coords(item, *points)
        self.canvas.itemconfig(item, state="normal", **kw)

    def _hide(self, item):
        self.canvas.itemconfig(item, state="hidden")

    @staticmethod
    def _segments(points):
        """Split a point list on None markers (wormhole jumps)."""
        segs, cur = [], []
        for p in points:
            if p is None:
                if len(cur) >= 2:
                    segs.append(cur)
                cur = []
            else:
                cur.append(p)
        if len(cur) >= 2:
            segs.append(cur)
        return segs

    def _draw_ghost(self, segs):
        """Show the saved ghost line, one canvas line per segment so
        wormhole jumps stay gaps instead of streaks. The lines are
        rebuilt only when the ghost actually changes; an empty list
        hides the ghost. New lines sit under the planets, where the
        old single ghost line lived."""
        key = tuple(tuple(tuple(p) for p in s) for s in segs) or None
        if key == getattr(self, "_ghost_key", None):
            return
        self._ghost_key = key
        for item in getattr(self, "ghost_items", []):
            self.canvas.delete(item)
        self.ghost_items = []
        for seg in segs:
            item = self.canvas.create_line(
                0, 0, 0, 0, fill=COLORS["ghost"], width=1, dash=(1, 4))
            self.canvas.coords(item, *self.PTS([v for pt in seg for v in pt]))
            if self.it_planets:
                self.canvas.tag_lower(item, self.it_planets[0]["body"])
            self.ghost_items.append(item)

    def draw_frame(self):
        c = self.canvas
        X, PTS = self.X, self.PTS
        # starfield twinkle (a few stars relight every quarter second)
        if self._twinkle_dirty:
            self._twinkle_dirty = False
            for item, base in self._lit:
                try:
                    c.itemconfig(item, fill=base)
                except tk.TclError:
                    pass
            self._lit = []
            for near, idx in self.twinkle:
                layer = self.it_stars_near if near else self.it_stars_far
                if idx < len(layer):
                    item = layer[idx]
                    base = c.itemcget(item, "fill")
                    c.itemconfig(item, fill=_blend(base, "#ffffff", 0.55))
                    self._lit.append((item, base))
        # grid and motion routes follow their settings (the items
        # exist per level; toggling just shows or hides them)
        grid_on = self.save["settings"].get("grid", False)
        for item in self.it_grid:
            c.itemconfig(item, state="normal" if grid_on else "hidden")
        routes_on = self.save["settings"].get("orbit_paths", True)
        for item in self.it_routes:
            c.itemconfig(item, state="normal" if routes_on else "hidden")
        # the pads and the docks move with the mission clock
        for i, spec in enumerate(self.start_specs):
            px, py = mover_at(spec, self.clock)
            pr = pad_r(spec)
            c.coords(self.it_pads[i]["ring"], X(px - pr), X(py - pr),
                     X(px + pr), X(py + pr))
            pad_on = pulse_on(spec.get("pulse"), self.clock)
            c.itemconfig(self.it_pads[i]["ring"],
                         outline=COLORS["dim"] if pad_on
                         else _blend(COLORS["dim"], "#0b1020", 0.65))
            c.itemconfig(self.it_pads[i]["label"],
                         fill=COLORS["dim"] if pad_on
                         else _blend(COLORS["dim"], "#0b1020", 0.65))
            c.coords(self.it_pads[i]["label"], X(px), X(py + pr + 12))
        for i, spec in enumerate(self.target_specs):
            px, py = mover_at(spec, self.clock)
            # a filled dock reads as taken (dimmed ring, no dot)
            filled = i in self.docked_docks
            dr = dock_r(spec)
            c.coords(self.it_docks[i]["ring"],
                     X(px - dr), X(py - dr),
                     X(px + dr), X(py + dr))
            dock_on = pulse_on(spec.get("pulse"), self.clock)
            c.itemconfig(self.it_docks[i]["ring"],
                         outline=COLORS["dim"] if filled
                         else _blend(COLORS["station"], "#0b1020", 0.65)
                         if not dock_on else COLORS["station"])
            if filled:
                c.itemconfig(self.it_docks[i]["dot"], state="hidden")
            else:
                c.coords(self.it_docks[i]["dot"], X(px - 5), X(py - 5),
                         X(px + 5), X(py + 5))
                c.itemconfig(self.it_docks[i]["dot"], state="normal",
                             fill=_blend(COLORS["station"], "#0b1020", 0.65)
                             if not dock_on else COLORS["station"])
            c.itemconfig(self.it_docks[i]["label"],
                         fill=_blend(COLORS["station"], "#0b1020", 0.65)
                         if not dock_on else COLORS["station"])
            c.coords(self.it_docks[i]["label"], X(px),
                     X(py + dr + 14))
        # ghost of the best run on this mission, one line per segment
        # so wormhole jumps stay gaps instead of streaks
        ghost = self.save["ghost"].get(str(self.level_i))
        if ghost and self.save["settings"].get("ghosts", True) \
                and self.state in ("aim", "fly"):
            self._draw_ghost(ghost["segs"])
        else:
            self._draw_ghost([])
        # planets (they move on the orbiting levels)
        labels_on = self.save["settings"].get("labels", True)
        for items, (px, py, r, mu, col, _lab, shape) in zip(self.it_planets,
                                                            self.planets):
            if shape:
                well_pts = _scaled_poly(shape, px, py, 1.7)
                c.coords(items["well"],
                         *[X(v) for q in well_pts for v in q])
                c.coords(items["body"],
                         *[X(v) for q in shape for v in q])
            else:
                c.coords(items["well"], X(px - r * 1.7), X(py - r * 1.7),
                         X(px + r * 1.7), X(py + r * 1.7))
                c.coords(items["body"], X(px - r), X(py - r), X(px + r),
                         X(py + r))
            c.coords(items["hi"], X(px - r * 0.35), X(py - r * 0.35),
                     X(px + r * 0.35), X(py + r * 0.35))
            c.coords(items["label"], X(px), X(py + r + 14))
            c.itemconfig(items["label"],
                         state="normal" if labels_on else "hidden")
            # a pulsing planet goes dim while its gravity is off,
            # so the blink reads at a glance (mu is exactly 0.0
            # only when a pulse is in its off phase)
            if mu == 0.0:
                c.itemconfig(items["body"],
                             fill=_blend(col, "#0b1020", 0.65),
                             outline="#3a4560")
                c.itemconfig(items["well"], outline="#0e1830")
                c.itemconfig(items["hi"], state="hidden")
            else:
                c.itemconfig(items["body"], fill=col,
                             outline="#ffd9a8" if mu < 0 else "#cdd8ff")
                c.itemconfig(items["well"],
                             outline="#ff9a3c" if mu < 0 else "#16294d")
                c.itemconfig(items["hi"], state="normal")
        # moving barriers ride their orbit/path on the mission clock
        moving_entries = [e for e in self.barriers
                          if _barrier_moves(e)]
        moving_polys = [poly for poly, e in zip(self.barrier_polys,
                                                self.barriers)
                        if _barrier_moves(e)]
        for item, poly, e in zip(self.it_barriers, moving_polys,
                                 moving_entries):
            c.coords(item, *[X(v) for q in poly for v in q])
            c.itemconfig(item, fill=BARRIER_FILL
                         if pulse_on(e.get("pulse"), self.clock)
                         else _blend(BARRIER_FILL, "#0b1020", 0.65))
        for item, e in zip(getattr(self, "it_static_barriers", []),
                           getattr(self, "_static_barrier_entries", [])):
            c.itemconfig(item, fill=BARRIER_FILL
                         if pulse_on(e.get("pulse")
                                     if isinstance(e, dict) else None,
                                     self.clock)
                         else _blend(BARRIER_FILL, "#0b1020", 0.65))
        # barrier labels ride the walls: the centroid follows the
        # polygon every frame, so a moving wall carries its name
        # with it; an unlabeled barrier shows nothing
        for item, poly, e in zip(getattr(self, "it_barrier_labels", []),
                                 self.barrier_polys, self.barriers):
            cx, cy = barrier_centroid(poly)
            c.coords(item, X(cx), X(cy))
            lab = e.get("label") if isinstance(e, dict) else ""
            c.itemconfig(item, text=lab,
                         state="normal" if labels_on and lab else "hidden")
        # wormhole mouths pulse gently - a moving pair rides the
        # mission clock, so the rings are repositioned every frame
        # like the cores and fuel, or they sit still where they
        # were created even though the mouths move
        wh_now = wormholes_at(self.wormholes, self.clock)
        for k, pair in enumerate(self.it_worms):
            ends = ((wh_now[k][0], wh_now[k][1]),
                    (wh_now[k][2], wh_now[k][3]))
            entry = self.wormholes[k] if k < len(self.wormholes) else ()
            mouth_pulses = [None, None]
            if isinstance(entry, dict):
                for m, key in enumerate(("a", "b")):
                    mv = entry.get(key)
                    mouth_pulses[m] = mv.get("pulse") \
                        if isinstance(mv, dict) else None
            for m, ((ring, dot), (wx, wy)) in enumerate(zip(pair, ends)):
                rad = wormhole_r(entry) + 4 + math.sin(self.clock * 3.0
                                                       + k * 1.7) * 2.5
                c.coords(ring, X(wx - rad), X(wy - rad), X(wx + rad),
                         X(wy + rad))
                c.coords(dot, X(wx - 4), X(wy - 4), X(wx + 4), X(wy + 4))
                on = pulse_on(mouth_pulses[m], self.clock)
                c.itemconfig(ring, outline=COLORS["warp"] if on
                             else "#3a4560")
                c.itemconfig(dot, fill=COLORS["warp"] if on
                             else _blend(COLORS["warp"], "#0b1020", 0.65))
        for i, (item, num, (_cx, _cy, got), spec) in enumerate(zip(
                self.it_cores, self.it_core_nums, self.cores,
                self.core_specs)):
            if got:
                self._hide(item)
                self._hide(num)
            else:
                # a moving core rides the clock - reposition its
                # diamond and number every frame or it sits still
                # where it was created even though the pickup moves
                cs = core_r(spec) / CORE_RADIUS
                core_pts = rotate_poly(
                    [[_cx, _cy - 8 * cs], [_cx + 6 * cs, _cy],
                     [_cx, _cy + 8 * cs], [_cx - 6 * cs, _cy]],
                    _cx, _cy, _pickup_rotation(spec))
                c.coords(item, *[X(v) for pt in core_pts for v in pt])
                c.itemconfig(item, fill=COLORS["core"]
                             if pulse_on(spec.get("pulse"), self.clock)
                             else _blend(COLORS["core"], "#0b1020", 0.65))
                c.coords(num, X(_cx), X(_cy))
                self._show(item)
                if i in self._core_numbers:
                    self._show(num)
                else:
                    self._hide(num)
        for (ring, dot), (_fx, _fy, got), spec in zip(
                self.it_fuel, self.fuel, self.fuel_specs):
            if got:
                self._hide(ring)
                self._hide(dot)
            else:
                # same for a moving fuel canister
                fs = fuel_r(spec) / FUEL_RADIUS
                angle = _pickup_rotation(spec)
                ring_pts = rotate_poly(
                    [[_fx - 8 * fs, _fy - 8 * fs],
                     [_fx + 8 * fs, _fy - 8 * fs],
                     [_fx + 8 * fs, _fy + 8 * fs],
                     [_fx - 8 * fs, _fy + 8 * fs]], _fx, _fy, angle)
                dot_pts = rotate_poly(
                    [[_fx - 3 * fs, _fy - 3 * fs],
                     [_fx + 3 * fs, _fy - 3 * fs],
                     [_fx + 3 * fs, _fy + 3 * fs],
                     [_fx - 3 * fs, _fy + 3 * fs]], _fx, _fy, angle)
                c.coords(ring, *[X(v) for pt in ring_pts for v in pt])
                c.coords(dot, *[X(v) for pt in dot_pts for v in pt])
                fuel_on = pulse_on(spec.get("pulse"), self.clock)
                c.itemconfig(ring, outline="#ff9a3c" if fuel_on
                             else _blend("#ff9a3c", "#0b1020", 0.65))
                c.itemconfig(dot, fill="#ff9a3c" if fuel_on
                             else _blend("#ff9a3c", "#0b1020", 0.65))
                self._show(ring)
                self._show(dot)
        # Live trail: only the current stretch (after the last wormhole
        # jump) is drawn, so no streak crosses the field at a warp.
        # The full trail, jumps included, still goes to the ghost.
        trail_segs = self._segments(self.trail)
        sample = trail_segs[-1][::2] if trail_segs else []
        if sample and sample[-1] != trail_segs[-1][-1]:
            sample.append(trail_segs[-1][-1])
        if len(sample) >= 2:
            self._show(self.it_trail, PTS([p for pt in sample for p in pt]))
        else:
            self._hide(self.it_trail)
        # the other flying probes' trails (same sampling as the
        # active one; a pad probe has no trail to draw)
        for j, item in enumerate(self.it_other_trails):
            if j == self.active or self.probes[j]["state"] != "fly":
                self._hide(item)
                continue
            segs = self._segments(self.probes[j]["trail"])
            smp = segs[-1][::2] if segs else []
            if smp and smp[-1] != segs[-1][-1]:
                smp.append(segs[-1][-1])
            if len(smp) >= 2:
                self._show(item, PTS([p for pt in smp for p in pt]))
            else:
                self._hide(item)

        prediction = None     # (flat_points, outcome)
        if self.state == "aim" and self.has_aim:
            vx, vy = self.aim_velocity()
            self._show(self.it_aim, PTS([self.x, self.y,
                                         self.x + vx * 0.35,
                                         self.y + vy * 0.35]))
            if self.preview_var.get():
                pts, outcome = predict_path(
                    self.x, self.y, vx, vy, self.specs,
                    self._first_open_dock_spec(),
                    t0=self.clock, wormholes=self.wormholes,
                    wh_cd=self.wh_cd, wh_pair=self.wh_pair,
                    barriers=self.barriers,
                    targets=self._open_dock_specs())
                prediction = (pts, outcome)
        else:
            self._hide(self.it_aim)

        if self.state == "fly" and \
                self.probes[self.active]["burns"] < self.burns_cap and \
                (self.drag is not None or self.burn_aim is not None):
            mx, my = self.drag if self.drag is not None else self.burn_aim
            dvx, dvy = self.burn_dv(mx, my)
            self._show(self.it_burn, PTS([self.x, self.y,
                                          self.x + dvx, self.y + dvy]))
            if self.preview_var.get():
                pts, outcome = predict_path(
                    self.x, self.y, self.vx + dvx, self.vy + dvy,
                    self.specs, self._first_open_dock_spec(),
                    t0=self.clock,
                    wormholes=self.wormholes, wh_cd=self.wh_cd,
                    wh_pair=self.wh_pair, barriers=self.barriers,
                    targets=self._open_dock_specs())
                prediction = (pts, outcome)
        else:
            self._hide(self.it_burn)

        if prediction is not None:
            pts, outcome = prediction
            segs = self._segments(pts)
            color = {"dock": COLORS["ok"], "crash": COLORS["danger"],
                     "lost": COLORS["dim"],
                     "flying": COLORS["predict"]}[outcome]
            for item, seg in zip(self.it_predicts, segs):
                self._show(item, PTS([p for pt in seg for p in pt]),
                           fill=color)
            for item in self.it_predicts[len(segs):]:
                self._hide(item)
        else:
            for item in self.it_predicts:
                self._hide(item)

        # particles
        for slot, item in enumerate(self.it_particles):
            if slot < len(self.particles):
                p = self.particles[slot]
                frac = 1.0 - p["life"] / p["max"]
                shades = self._particle_shades(p["family"])
                shade = shades[min(3, int(frac * 4))]
                rad = max(0.8, p["size"] * (1.0 - frac * 0.6))
                self._show(item, PTS([p["x"] - rad, p["y"] - rad,
                                      p["x"] + rad, p["y"] + rad]),
                           fill=shade)
            else:
                self._hide(item)

        if self.state == "ended" and self.end_reason == "crash":
            self._hide(self.it_probe)
            self._show(self.it_crash, PTS([self.x, self.y]))
        else:
            self._hide(self.it_crash)
            self._show(self.it_probe,
                       PTS(self._probe_item_coords(self.x, self.y)))
        # the other probes: small dots at their records (hidden when
        # docked or lost - only pad / flying probes are on the field;
        # the active probe is the full-size one, not a dot)
        for j, item in enumerate(self.it_other_probes):
            pr = self.probes[j]
            if j != self.active and pr["state"] in ("pad", "fly"):
                self._show(item, PTS([pr["x"] - 4, pr["y"] - 4,
                                      pr["x"] + 4, pr["y"] + 4]))
            else:
                self._hide(item)
        if self.paused:
            self._show(self.it_paused)
        else:
            self._hide(self.it_paused)

    # ---------------- random mission generator ----------------
    def new_random_level(self):
        if self.mode == "editor":
            self.exit_editor()
        lv = generate_random_level()
        self.session_levels.append(lv)
        self.load_level(len(self.all_levels()) - 1)
        self.message = ("Random mission generated - its design line was "
                        "flown and verified before you saw it.")
        self.sync_ui()

    # ---------------- level editor ----------------
    @staticmethod
    def _fresh_editor(lv):
        """Build a complete editor dict from a level dict. This is
        the ONE place an editor dict is made - enter_editor and
        editor_clear both use it, so they can never drift apart and
        leave a key out (a missing 'barriers' key once made every
        redraw after Clear die, so nothing could be placed)."""
        specs = level_specs(lv)
        snap = planet_snapshot(specs, 0.0)
        planets = []
        for sp, pos in zip(specs, snap):
            p = {"x": round(pos[0]), "y": round(pos[1]),
                 "r": sp["r"], "color": sp["color"],
                 "label": sp["label"]}
            if sp.get("orbit"):
                p["orbit"] = dict(sp["orbit"])
            if sp.get("path"):
                p["path"] = {"pts": [list(q) for q in sp["path"]["pts"]],
                             "speed": sp["path"].get("speed", 60.0),
                             "phase": sp["path"].get("phase", 0.0),
                             "loop": sp["path"].get("loop") is True}
            if sp.get("repel"):
                p["repel"] = True
            if sp.get("mass") is not None:
                p["mass"] = sp["mass"]
            if sp.get("pulse"):
                p["pulse"] = dict(sp["pulse"])
            if sp.get("shape"):
                p["shape"] = [list(q) for q in sp["shape"]]
            planets.append(p)
        ed = {
            "planets": planets,
            "starts": [normalize_mover(s) for s in level_starts(lv)],
            "targets": [normalize_mover(t) for t in level_targets(lv)],
            "cores": [_pickup_copy(c) for c in lv["cores"]],
            "fuel": [_pickup_copy(f) for f in lv.get("fuel", [])],
            "wormholes": [_wormhole_copy(w)
                         for w in level_wormholes(lv)],
            "barriers": [_barrier_copy(b) for b in level_barriers(lv)],
            "core_order": bool(lv.get("core_order", False)),
            "drag": None, "sel": [], "worm_next": None,
            "drag_x": None, "drag_y": None,
            "drag_mouth": None,
            "marquee": None, "marquee_add": False,
            "_marquee_prev_sel": None,
            "_marquee_prev_motion": None,
            "_drag_before": None,
            "orbit_next": None, "path_next": None,
            "orbit_mover": None, "path_mover": None,
            "orbit_barrier": None, "path_barrier": None,
            "orbit_core": None, "path_core": None,
            "orbit_fuel": None, "path_fuel": None,
            "orbit_wormhole": None, "path_wormhole": None,
            "shape_poly": None, "motion_sel": None,
            "custom_idx": None,
            "_src_idx": None,
            "barrier_poly": None, "barrier_rect": None,
            "barrier_cur": None, "delbarrier_poly": None,
            "delbarrier_rect": None, "delbarrier_cur": None}
        # barriers without a label (plain polygons from old customs
        # and share codes) get the lowest free B-number on open,
        # the same rule a pasted planet uses for P-numbers: the
        # editor always shows a name. Planets have no such fallback
        # - the model requires their labels - so this follows the
        # paste rule. In flight an unlabeled barrier shows nothing.
        for i, b in enumerate(ed["barriers"]):
            if isinstance(b, dict) and b.get("label"):
                continue
            ed["barriers"][i] = OrbitalGame._ed_label_barrier(
                b, OrbitalGame._ed_free_barrier_label(ed))
        # stamp the resolved order numbers into the editor's core
        # dicts, so the saved level carries explicit numbers: a
        # legacy boolean True becomes its list-order number, a
        # duplicate int is reassigned, and a core_order level's
        # cores become 1..N (a plain [x, y] core becomes a dict).
        # core_order itself stays set - it still means "all cores
        # in list order" until a numbering edit converts the level
        # to explicit numbers (see _ed_core_numbered_toggled).
        nums = _ordered_core_numbers(ed["cores"], ed["core_order"])
        for i, n in nums.items():
            e = ed["cores"][i]
            if isinstance(e, dict):
                e["numbered"] = n
            else:
                ed["cores"][i] = {"x": e[0], "y": e[1], "numbered": n}
        return ed

    def enter_editor(self):
        if self.mode == "editor":
            return
        if self.editor is not None:
            # The editor survives a playtest so Playtest -> Editor
            # returns to the same work - but it must not survive a
            # move to a different level: entering the editor on
            # another level would show the old level's work and
            # Save would overwrite the old level. Keep it only when
            # it was built for this level (or for a blank new level,
            # _src_idx None), or when the open level is this
            # editor's own playtest temp.
            src = self.editor.get("_src_idx")
            is_playtest = (self._playtest_pos is not None
                           and self.level_i == len(LEVELS)
                           + len(self.save["custom"])
                           + self._playtest_pos)
            if src is not None and self.level_i != src \
                    and not is_playtest:
                if self._playtest_pos is not None \
                        and self._playtest_pos < len(self.session_levels):
                    del self.session_levels[self._playtest_pos]
                self._playtest_pos = None
                self.editor = None
        if self.editor is None and self.level_i < len(LEVELS):
            # belt and braces for the greyed-out button: a fresh
            # editor on a campaign mission would have to save as a
            # copy, so refuse it outright. (Re-entering an editor
            # that already exists is fine - that work is already
            # a custom in progress.)
            self.message = ("The editor is only for your own levels - "
                            "open My levels to build a new one or edit "
                            "a saved one.")
            self.sync_ui()
            return
        self.mode = "editor"
        if self.editor is None:
            lv = self.lv
            self.editor = self._fresh_editor(lv)
            # a fresh editor means fresh box tracking: keys recorded
            # for the old editor's items would collide with the new
            # one's same-index items and commit stale box values
            self._ed_box_synced = {}
            self.editor["_src_idx"] = self.level_i
            self._playtest_pos = None
            # a fresh edit starts with a fresh undo history
            self._ed_undo = []
            self._ed_redo = []
            start = len(LEVELS)
            if start <= self.level_i < start + len(self.save["custom"]):
                # editing a saved custom: Save updates it in place
                self.editor["custom_idx"] = self.level_i - start
                shown_name = lv["name"]
            else:
                shown_name = lv["name"] + " copy"
            self.ed_name.delete(0, "end")
            self.ed_name.insert(0, shown_name)
            self.ed_sub.delete(0, "end")
            self.ed_sub.insert(0, lv.get("sub", ""))
            self._box_set_text(self.ed_par, "par", str(lv["par"]))
            self._box_set_text(self.ed_burns, "burns",
                               str(lv["max_burns"]))
            self._box_set_text(self.ed_time, "time",
                               "%g" % float(
                                   lv.get("time_limit", FLIGHT_TIMEOUT)))
            self._box_set_text(self.ed_probes, "probes",
                               str(level_probes(lv)))
            self._box_set_text(self.ed_probe_par, "probe_par",
                               str(level_probe_par(lv)))
            self.ed_probe_mode.set(
                "All at once" if level_probe_mode(lv) == PROBE_MODE_SIM
                else "One at a time")
        self.overlay.place_forget()
        # Pack in the bar's proper slot, above the canvas: a plain
        # pack() appends it below the pager, where the fixed-size
        # window clips it out of sight (the "editor has no tools" bug).
        self.ed_bar.pack(fill="x", before=self.canvas)
        if self.ed_bar2 is not None:
            self.ed_bar2.pack(fill="x", before=self.canvas)
        self.ed_sub_row.pack(fill="x", before=self.canvas)
        self.ed_probe_row.pack(fill="x", before=self.canvas)
        self.ed_clip_row.pack(fill="x", before=self.canvas)
        self.hud1.config(text="Level Editor")
        self.hud2.config(text="  Build a mission, then Playtest it or "
                              "Save level to keep it.")
        self.stats.config(text="  Editor mode - nothing is saved until "
                               "you press Save level.")
        self.ed_dirty = True
        self.canvas.focus_set()
        self._fit_window()

    def _dialog_window(self, key, parent=None):
        """Make a dialog window, at most one per key: if a window
        with this key is already open, raise it instead of making
        a second one and return None. Callers return early on
        None. The window unregisters itself when destroyed."""
        old = self._open_dialogs.get(key)
        if old is not None:
            if old.winfo_exists():
                try:
                    # Bring it back visibly first: a dialog that
                    # was withdrawn (or iconified, where the
                    # window manager allows it) stays unmapped
                    # through lift/focus/grab alone, so re-opening
                    # it wedged the game - the modal grab held on
                    # an invisible window, with the toolbar blocked
                    # and no way to close it. deiconify on an
                    # already-mapped window is a no-op.
                    old.deiconify()
                    old.lift()
                    old.focus_set()
                    # Re-assert the grab too: a dialog can be
                    # open but ungrabbed (the guarded grab below
                    # can fail on a fresh Toplevel, and the
                    # _grab_dialog retry can give up), and
                    # re-invoking the opener is the only way the
                    # player has to reach it again - without this
                    # the dialog stayed ungrabbed and clicks kept
                    # leaking through to the game behind it.
                    old.grab_set()
                except tk.TclError:
                    pass
                return None
            self._open_dialogs.pop(key, None)
        win = tk.Toplevel(parent if parent is not None else self.root)
        self._open_dialogs[key] = win
        # The window this dialog belongs to, for _fit_dialog:
        # transient dialogs inherit the parent's position, so a
        # main window parked near a screen edge would otherwise
        # push the dialog half off screen with it.
        win._orbital_anchor = parent if parent is not None \
            else self.root
        # Modal: the dialog stays on top of its parent and takes
        # all input until it is closed, so the main window cannot
        # be played on while any dialog is open.
        win.transient(parent if parent is not None else self.root)
        try:
            win.grab_set()
        except tk.TclError:
            # A fresh Toplevel is not viewable yet, so the grab
            # can fail here the same way it did for the rename
            # dialogs (154k) - retry once idle instead of leaving
            # the dialog ungrabbed with clicks leaking through to
            # the game behind it. The retry is guarded: if the
            # dialog was destroyed first, it does nothing.
            def _retry(w=win):
                if not w.winfo_exists():
                    return
                try:
                    w.grab_set()
                except tk.TclError:
                    pass
            win.after_idle(_retry)
        # A modal dialog blocks all input while it is open, so a
        # live flight must pause when one opens - otherwise the
        # clock keeps eating the run while the player cannot act.
        # Unlike alt-tab this is not the player's choice, so it
        # pauses regardless of the pause-on-unfocus setting, and
        # only when a probe is actually flying (the same fly-only
        # rule as _on_focus_out - a dialog in aim state, or from
        # the editor, never pauses). Re-raise of an already-open
        # dialog returns above and never reaches this.
        if self.mode == "play" and not self.paused and (
                getattr(self, "state", "aim") == "fly" or any(
                    pr.get("state") == "fly"
                    for pr in getattr(self, "probes", []))):
            self.toggle_pause()
        # The modal grab swallows the mouse release, so a drag
        # held when the dialog opens would never reach
        # _release_at: it would go stale, and Space would fire it
        # after the dialog closes (and the flight resumes) without
        # the player ever re-aiming. End it here, the way a
        # release while paused does. A completed burn aim is not
        # a held drag and survives, as it should.
        self.drag = None

        def _forget(event, k=key, w=win):
            if event.widget is w:
                self._open_dialogs.pop(k, None)
                # When the last dialog closes, hand focus back to
                # the main window: without this, focus is left
                # nowhere and the next hotkey never reaches the
                # game (on Windows the window manager usually
                # restores it, but under Xvfb - and any manager
                # that does not - it stays lost). Only when no
                # dialog remains: closing one of two open dialogs
                # leaves focus inside the one still open.
                if not self._open_dialogs:
                    try:
                        if self.root.winfo_exists():
                            self.root.focus_set()
                    except tk.TclError:
                        pass
                else:
                    # The grab dies with the window that held it:
                    # hand it back to the dialog still open, or
                    # the modal parent is left ungrabbed and
                    # clicks leak through to the game behind it
                    # (proven: closing the My-levels rename left
                    # My levels with no grab at all). Only the
                    # grab: focus is deliberately NOT moved here -
                    # the game restores focus only when the LAST
                    # dialog closes (154i), and the window manager
                    # restores it to the remaining dialog on real
                    # systems. Moving it here also broke the last
                    # close: focus sat in the dialog being destroyed,
                    # so the final root.focus_set() found no X
                    # focus left to work with.
                    try:
                        rest = next(
                            reversed(self._open_dialogs.values()))
                        if rest.winfo_exists():
                            rest.grab_set()
                    except tk.TclError:
                        pass

        win.bind("<Destroy>", _forget)
        # Clicking anywhere that is not a text box drops focus
        # (see _click_defocus): the dialog's own entries keep
        # working, and focus never escapes to the main window
        # while this modal dialog is open.
        win.bind("<Button-1>", self._click_defocus)
        win.bind("<Button-2>", self._click_defocus)
        win.bind("<Button-3>", self._click_defocus)
        return win

    def _grab_dialog(self, win):
        """Take the modal grab for a finished dialog window. A
        fresh Toplevel is not viewable yet when its builder runs,
        so grabbing mid-build raises "grab failed: window not
        viewable" and aborts the rest of the build - the rename
        dialogs used to grab before their buttons existed, and
        came up buttonless with no Return binding. Call this
        only once the dialog is fully built (and fitted): force
        the mapping through first, then grab; if it still is not
        viewable, retry once idle - the dialog is complete by
        then, so at worst it is briefly non-modal instead of
        broken."""
        try:
            win.update_idletasks()
            win.grab_set()
        except tk.TclError:
            def _retry(w=win):
                if not w.winfo_exists():
                    return
                try:
                    w.grab_set()
                except tk.TclError:
                    pass
            win.after_idle(_retry)

    def _fit_dialog(self, win):
        """Put a finished dialog fully on screen. Centres it on
        the window it belongs to (its anchor - see
        _dialog_window) and clamps the position inside the
        usable screen, so a dialog opened while the main window
        sits near an edge can never end up off screen. A
        _scrollable_dialog gets its canvas capped first (see
        _fit_scrollable) so a dialog bigger than the usable
        screen scrolls instead of spilling off the edges. A
        plain dialog that still overflows is clamped to the
        work area instead of spilling off it. Call after the
        dialog's content is built, before the user sees it."""
        win.update_idletasks()
        wa = self._work_area()
        max_w = wa[2] - wa[0] - 16
        max_h = wa[3] - wa[1] - 16
        canvas = getattr(win, "_orbital_canvas", None)
        if canvas is not None:
            self._fit_scrollable(win, canvas, max_w, max_h)
            win.update_idletasks()
        w = min(win.winfo_reqwidth(), max_w)
        h = min(win.winfo_reqheight(), max_h)
        anchor = getattr(win, "_orbital_anchor", None) or self.root
        ax, ay = anchor.winfo_x(), anchor.winfo_y()
        if ax < -10000 or ay < -10000:
            ax, ay = 0, 0
        aw = anchor.winfo_reqwidth()
        ah = anchor.winfo_reqheight()
        x = ax + (aw - w) // 2
        y = ay + (ah - h) // 2
        x = max(wa[0], min(x, wa[2] - w))
        y = max(wa[1], min(y, wa[3] - h))
        win.geometry("%dx%d+%d+%d" % (w, h, x, y))

    def _scrollable_dialog(self, key, parent=None, padx=14, pady=12):
        """Create a dialog whose content is built inside a scrolling
        canvas from the start, and return (win, body, buttons):
        build the content in body, put the fixed buttons in
        buttons, and call _fit_dialog(win) when the content is
        built. The scroll container MUST exist before the
        content: Tk cannot re-parent a widget after creation -
        pack/grid/place -in only change the packing context, the
        window keeps the parent it was made with - so the old
        _scroll_dialog, which tried to move finished content into
        a canvas afterwards, left the content behind the canvas
        and scrolled an empty frame (the Rewards dialog showed
        a blank window with only a sliver of content peeking
        through at the bottom). Returns (None, None, None) when
        a window with this key is already open."""
        win = self._dialog_window(key, parent)
        if win is None:
            return None, None, None
        win.configure(bg="#0b1020")
        buttons = tk.Frame(win, bg="#0b1020")
        buttons.pack(side="bottom", fill="x")
        wrap = tk.Frame(win, bg="#0b1020")
        wrap.pack(side="top", fill="both", expand=True)
        canvas = tk.Canvas(wrap, bg="#0b1020", highlightthickness=0)
        scroll = tk.Scrollbar(wrap, orient="vertical",
                              command=canvas.yview)
        canvas.configure(yscrollcommand=scroll.set)
        inner = tk.Frame(canvas, bg="#0b1020")
        canvas.create_window((0, 0), window=inner, anchor="nw")
        body = tk.Frame(inner, bg="#0b1020")
        body.pack(padx=padx, pady=pady)
        canvas.pack(side="left", fill="both", expand=True)
        win._orbital_canvas = canvas
        win._orbital_scroll = scroll
        win._orbital_inner = inner
        win._orbital_body = body
        win._orbital_buttons = buttons

        def _on_inner_config(_event=None):
            bbox = canvas.bbox("all")
            if bbox:
                canvas.configure(scrollregion=bbox)

        inner.bind("<Configure>", _on_inner_config)

        def _on_wheel(event):
            d = getattr(event, "delta", 0)
            if d:
                canvas.yview_scroll(-1 if d > 0 else 1, "units")
            return "break"

        # Wheel events land on the widget under the cursor, so
        # bind them on the whole dialog (events bubble up to
        # the toplevel) - binding only the canvas would scroll
        # only when the cursor is exactly over it.
        for seq, fn in (("<MouseWheel>", _on_wheel),
                        ("<Button-4>",
                         lambda e: canvas.yview_scroll(-1, "units")),
                        ("<Button-5>",
                         lambda e: canvas.yview_scroll(1, "units"))):
            win.bind(seq, fn)
        return win, body, buttons

    def _fit_scrollable(self, win, canvas, max_w, max_h):
        """Size the scrolling canvas of a _scrollable_dialog so
        the whole window fits the work area: the canvas is capped
        at the content size or the work area minus the fixed
        buttons, whichever is smaller, and the scrollbar appears
        only when the content overflows. The buttons stay fixed
        at the bottom and the content starts at the top."""
        inner = win._orbital_inner
        scroll = win._orbital_scroll
        buttons = win._orbital_buttons
        win.update_idletasks()
        cw = inner.winfo_reqwidth()
        ch = inner.winfo_reqheight()
        bh = buttons.winfo_reqheight()
        canvas_h = min(ch, max(100, max_h - bh))
        canvas_w = min(cw, max_w)
        if ch > canvas_h:
            scroll.pack(side="right", fill="y")
            if canvas_w + 13 > max_w:
                canvas_w = max(100, max_w - 13)
        else:
            scroll.pack_forget()
        canvas.configure(width=canvas_w, height=canvas_h)
        if cw > canvas_w:
            hscroll = tk.Scrollbar(canvas.master,
                                   orient="horizontal",
                                   command=canvas.xview)
            canvas.configure(xscrollcommand=hscroll.set)
            hscroll.pack(side="bottom", fill="x")
        win.update_idletasks()
        # The canvas was capped at the work area, but the window
        # also holds the fixed buttons below it - without this
        # the window ends up taller than the work area by exactly
        # the buttons' height. Shrink the canvas by the excess:
        # the window shrinks by the same amount, the buttons stay.
        over_h = win.winfo_reqheight() - max_h
        if over_h > 0:
            canvas.configure(height=max(100, canvas_h - over_h))
        over_w = win.winfo_reqwidth() - max_w
        if over_w > 0:
            canvas.configure(width=max(100, canvas_w - over_w))
        win.update_idletasks()
        bbox = canvas.bbox("all")
        if bbox:
            canvas.configure(scrollregion=bbox)
        canvas.yview_moveto(0)

    def editor_help_dialog(self):
        """Show the editor help in a window (from the Help button)."""
        win, body, buttons = self._scrollable_dialog(
            "editor_help", padx=0, pady=0)
        if win is None:
            return
        win.title("Editor help")
        win.resizable(False, False)
        tk.Label(body, bg="#0b1020", fg=COLORS["text"],
                 font=("Consolas", self.FS(11), "bold"),
                 text="Editor help").pack(padx=14, pady=(12, 2))
        tk.Label(body, bg="#0b1020", fg=COLORS["dim"],
                 font=("Consolas", self.FS(10)), justify="left",
                 wraplength=int(540 * self.S),
                 text=EDITOR_HELP_TEXT).pack(padx=14)
        tk.Button(buttons, text="Close", command=win.destroy,
                  bg="#16213c", fg=COLORS["text"],
                  activebackground="#22335c", relief="flat",
                  padx=12, pady=4, takefocus=0).pack(pady=(8, 12))
        self._fit_dialog(win)

    def new_level_editor(self):
        """Open a blank editor for a brand-new custom level.
        Reached only from My levels; Save creates the level.
        (editor_clear builds the blank level and resets the
        fields, and enter_editor with an editor dict already set
        just shows the editor UI instead of loading the open
        level - so a campaign mission can never leak in.)"""
        if self.mode == "editor":
            return
        self.editor_clear()
        # A blank level starts with a blank undo history: without
        # this, Ctrl+Z here undid the previous level's edits into
        # the new level (enter_editor only resets the stacks when
        # the editor is None, and editor_clear just made one).
        self._ed_undo = []
        self._ed_redo = []
        self.enter_editor()

    def exit_editor(self):
        if self.mode != "editor":
            return
        # Commit typed-but-uncommitted box values first (the
        # canvas-press commit): the Exit button is takefocus=0,
        # so no FocusOut fires before it, and a typed Deg - a
        # saved setting, not level work - was silently dropped
        # on the way out. The level work itself still goes away
        # unsaved below, exactly as before.
        self._ed_commit_all_boxes()
        self.mode = "play"
        self.ed_bar.pack_forget()
        if self.ed_bar2 is not None:
            self.ed_bar2.pack_forget()
        self.ed_sub_row.pack_forget()
        self.ed_probe_row.pack_forget()
        self.ed_clip_row.pack_forget()
        self.canvas.focus_set()
        # Exit leaves without saving, so the in-memory edit goes
        # away with it: without this, opening the editor on another
        # level showed the old level's work and Save overwrote the
        # wrong level. (Playtest returns through enter_editor, not
        # here, so in-progress work survives a playtest.)
        # Leaving the editor drops the playtest temp with it: without
        # this the temp stays in the pager, the next playtest appends
        # a second one, and Exit leaves the player standing on the
        # temp level instead of the level they were editing.
        if self._playtest_pos is not None \
                and self._playtest_pos < len(self.session_levels):
            del self.session_levels[self._playtest_pos]
        self._playtest_pos = None
        self.editor = None
        self.load_level(min(self.level_i, len(self.all_levels()) - 1))
        self._fit_window()

    def _editor_level(self, name_suffix=""):
        ed = self.editor
        # Save / Playtest commit the level and selection boxes
        # (a typed value is capped and written back), but never
        # the Deg setting: Deg is global, not level data (F26 4a).
        self._ed_commit_all_boxes(include_deg=False)
        try:
            par = int(self.ed_par.get())
        except Exception:
            par = 2
        try:
            burns = int(self.ed_burns.get())
        except Exception:
            burns = 4
        par = max(1, min(20, par))
        burns = max(par, min(20, burns))
        try:
            time_limit = float(self.ed_time.get())
        except Exception:
            time_limit = FLIGHT_TIMEOUT
        time_limit = max(10.0, min(120.0, time_limit))
        try:
            probes = int(self.ed_probes.get())
        except Exception:
            probes = 1
        try:
            probe_par = int(self.ed_probe_par.get())
        except Exception:
            probe_par = 1
        probes = max(1, min(len(ed["starts"]), probes))
        probe_par = max(1, min(len(ed["targets"]), probes, probe_par))
        # the boxes show what was saved, not what was typed: the
        # cross-clamps above (probes against pads, probe par
        # against docks and probes, burns against par) are the
        # final authority, and the box must match the level
        self._box_set_text(self.ed_par, "par", str(par))
        self._box_set_text(self.ed_burns, "burns", str(burns))
        self._box_set_text(self.ed_time, "time", "%g" % time_limit)
        self._box_set_text(self.ed_probes, "probes", str(probes))
        self._box_set_text(self.ed_probe_par, "probe_par",
                           str(probe_par))
        probe_mode = PROBE_MODE_SIM if self.ed_probe_mode.get() \
            == "All at once" else PROBE_MODE_SEQ
        if probes <= 1:
            probe_mode = PROBE_MODE_SEQ
        name = (self.ed_name.get().strip() or "Custom mission")[:LEVEL_NAME_MAX] + name_suffix
        sub = self.ed_sub.get().strip()[:120] \
            or "A mission built in the editor."
        planets = []
        for p in ed["planets"][:24]:
            q = dict(p)
            q["label"] = str(q.get("label", ""))[:18]
            if q.get("mass") == 1.0:
                # mass 1.0 is the default and is dropped everywhere
                # else (level_specs, codes) - don't let a saved
                # level carry the redundant key.
                del q["mass"]
            if "orbit" in q:
                q["orbit"] = dict(q["orbit"])
            if "path" in q:
                q["path"] = {"pts": [list(pt) for pt in q["path"]["pts"][:20]],
                             "speed": q["path"].get("speed", 60.0),
                             "phase": q["path"].get("phase", 0.0),
                             "loop": q["path"].get("loop") is True}
            if "shape" in q:
                q["shape"] = [list(pt) for pt in q["shape"][:SHAPE_MAX_PTS]]
            if "pulse" in q:
                q["pulse"] = dict(q["pulse"])
            planets.append(q)
        out = {"name": name, "sub": sub,
               "start": _mover_out(ed["starts"][0], PAD_RADIUS),
               "target": _mover_out(ed["targets"][0], DOCK_RADIUS),
               "starts": [_mover_out(s, PAD_RADIUS)
                          for s in ed["starts"][:STARTS_MAX]],
               "targets": [_mover_out(t, DOCK_RADIUS)
                           for t in ed["targets"][:DOCKS_MAX]],
               "probes": probes, "probe_par": probe_par,
               "probe_mode": probe_mode,
               "par": par, "max_burns": burns,
               "planets": planets,
               "cores": [_pickup_out(c, CORE_RADIUS)
                         for c in ed["cores"][:24]],
               "core_order": bool(ed.get("core_order", False)),
               "fuel": [_pickup_out(f, FUEL_RADIUS)
                        for f in ed["fuel"][:FUEL_MAX]],
               "wormholes": [_wormhole_copy(w) for w in ed["wormholes"][:8]],
               "barriers": [_barrier_copy(b) for b in ed["barriers"][:BARRIER_MAX]]}
        if time_limit != FLIGHT_TIMEOUT:
            out["time_limit"] = time_limit
        return out

    def editor_playtest(self):
        lv = self._editor_level(" (playtest)")
        if self._playtest_pos is not None \
                and self._playtest_pos < len(self.session_levels):
            # reusing the one playtest slot: playtesting again
            # replaces the temp level instead of stacking another
            self.session_levels[self._playtest_pos] = lv
            idx = len(LEVELS) + len(self.save["custom"]) \
                + self._playtest_pos
        else:
            self.session_levels.append(lv)
            self._playtest_pos = len(self.session_levels) - 1
            idx = len(self.all_levels()) - 1
        self.mode = "play"
        self.ed_bar.pack_forget()
        if self.ed_bar2 is not None:
            self.ed_bar2.pack_forget()
        self.ed_sub_row.pack_forget()
        self.ed_probe_row.pack_forget()
        self.ed_clip_row.pack_forget()
        self.canvas.focus_set()
        self.load_level(idx)
        self._fit_window()

    def _unique_custom_name(self, name, exclude=None):
        """A name no other saved custom level has, and no default
        (campaign) mission has either - a custom named like a
        campaign mission gets (1), (2), ... appended until it is
        free. Returns None when even the first suffix would push
        the name past the 60 character cap - the caller must refuse
        the save instead of truncating. `exclude` is the custom
        index being renamed or updated in place, whose own name
        does not count as taken."""
        name = str(name).strip()[:LEVEL_NAME_MAX]
        taken = {lv.get("name") for i, lv in enumerate(self.save["custom"])
                 if i != exclude}
        taken |= {lv.get("name") for lv in LEVELS}
        if name not in taken:
            return name
        n = 1
        while True:
            cand = f"{name} ({n})"
            if len(cand) > LEVEL_NAME_MAX:
                return None
            if cand not in taken:
                return cand
            n += 1

    def editor_save(self):
        lv = self._editor_level()
        idx = self.editor.get("custom_idx")
        unique = self._unique_custom_name(
            lv["name"], exclude=idx if idx is not None else None)
        if unique is None:
            # the name is taken and numbering it would pass the cap:
            # stay in the editor so the name can be shortened
            self.message = ("That name is taken and adding ' (1)' "
                            "would pass 60 characters - shorten the "
                            "name first.")
            return
        lv["name"] = unique
        if idx is not None and 0 <= idx < len(self.save["custom"]):
            # editing a saved custom: update it in place, keeping
            # its stars / cores / ghost records at that index
            self.save["custom"][idx] = lv
            self.store_save()
            saved_idx = len(LEVELS) + idx
            saved_msg = f"Updated '{lv['name']}'."
        else:
            # creating a new level costs orbytes: refuse if short,
            # so the balance never goes negative
            if int(self.save.get("orbytes", 0)) < CREATE_LEVEL_COST:
                self.message = (
                    f"Not enough orbytes - creating a level costs "
                    f"{CREATE_LEVEL_COST} orbytes.")
                return
            if not messagebox.askyesno(
                    "Create level",
                    f"Create '{lv['name']}' for "
                    f"{CREATE_LEVEL_COST} orbytes?"):
                return
            self.save["orbytes"] = int(self.save.get("orbytes", 0)) \
                - CREATE_LEVEL_COST
            self._bump_stat("orbytes_spent", CREATE_LEVEL_COST)
            self.save["custom"].append(lv)
            self._clear_records_at(
                len(LEVELS) + len(self.save["custom"]) - 1)
            self.store_save()
            saved_idx = len(LEVELS) + len(self.save["custom"]) - 1
            saved_msg = (f"Saved '{lv['name']}' - {CREATE_LEVEL_COST} "
                         "orbytes - it now lives after "
                         "the campaign in the pager.")
        self.mode = "play"
        self.ed_bar.pack_forget()
        if self.ed_bar2 is not None:
            self.ed_bar2.pack_forget()
        self.ed_sub_row.pack_forget()
        self.ed_probe_row.pack_forget()
        self.ed_clip_row.pack_forget()
        self.canvas.focus_set()
        self.load_level(saved_idx)
        self.message = saved_msg
        self.sync_ui()
        self._fit_window()
        # the work is saved now, so the editor starts fresh from the
        # saved level next time it opens (and a stale playtest temp
        # from this edit goes away with it)
        self.editor = None
        if self._playtest_pos is not None \
                and self._playtest_pos < len(self.session_levels):
            del self.session_levels[self._playtest_pos]
        self._playtest_pos = None

    def share_level(self):
        """Turn the open level (or the editor's work-in-progress) into
        a text code, copy it to the clipboard, and show it in a window
        so it can also be copied by hand."""
        win = self._dialog_window("share")
        if win is None:
            return
        lv = self._editor_level() if self.mode == "editor" else self.lv
        code = level_to_code(lv)
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(code)
            self.root.update()
        except Exception:
            pass
        win.title("Share level")
        win.resizable(False, False)
        win.configure(bg="#0b1020")
        tk.Label(win, bg="#0b1020", fg=COLORS["text"],
                 font=("Consolas", self.FS(11), "bold"),
                 text=f"Share '{lv['name']}'").pack(padx=14, pady=(12, 2))
        tk.Label(win, bg="#0b1020", fg=COLORS["dim"],
                 font=("Consolas", self.FS(10)), wraplength=int(430 * self.S),
                 justify="left",
                 text="This code is already on your clipboard. Send it "
                      "to anyone who has Orbital - they press Paste "
                      "level and the mission appears in their game."
                 ).pack(padx=14)
        txt = tk.Text(win, width=62, height=5, wrap="char",
                      bg="#16213c", fg=COLORS["text"], relief="flat",
                      font=("Consolas", self.FS(9)))
        txt.insert("1.0", code)
        txt.pack(padx=14, pady=8)
        tk.Button(win, text="Close", command=win.destroy, bg="#16213c",
                  fg=COLORS["text"], activebackground="#22335c",
                  relief="flat", padx=12, pady=4,
                  takefocus=0).pack(pady=(0, 12))
        self._fit_dialog(win)
        self.message = f"Share code for '{lv['name']}' copied to clipboard."
        if self.mode != "editor":
            self.sync_ui()

    def _record_recent(self, code):
        """Remember a level code, newest first (max 8, no duplicates).
        Called on every successful paste / file import."""
        code = "".join(str(code).split())
        if not code:
            return
        recents = [c for c in self.save.get("recent_codes", [])
                   if c != code]
        self.save["recent_codes"] = [code] + recents[:7]

    def _clear_records_at(self, idx):
        """A brand-new level has no best yet: drop any records at its
        index, which can only be leftovers from a session level that
        used to sit there."""
        key = str(idx)
        for field in ("stars", "cores", "flybys", "ghost", "times"):
            self.save[field].pop(key, None)

    def _import_code(self, code_text):
        """Decode a share code and save it as a custom level.
        Importing costs IMPORT_LEVEL_COST orbytes (same as creating).
        Returns (level, None) on success, (None, error) on failure,
        (None, None) when the user declines the confirm dialog."""
        try:
            lv = code_to_level(code_text)
        except ValueError as exc:
            return None, str(exc)
        unique = self._unique_custom_name(lv["name"])
        if unique is None:
            return None, (f"A level named '{lv['name']}' already "
                          "exists and adding ' (1)' would pass 60 "
                          "characters - rename one of them first.")
        lv["name"] = unique
        if int(self.save.get("orbytes", 0)) < IMPORT_LEVEL_COST:
            return None, ("Not enough orbytes - importing a level "
                          f"costs {IMPORT_LEVEL_COST} orbytes.")
        if not messagebox.askyesno(
                "Import level",
                f"Import '{lv['name']}' for {IMPORT_LEVEL_COST} "
                "orbytes?"):
            return None, None
        self.save["orbytes"] = (int(self.save.get("orbytes", 0))
                                - IMPORT_LEVEL_COST)
        self._bump_stat("orbytes_spent", IMPORT_LEVEL_COST)
        self.save["custom"].append(lv)
        self._clear_records_at(len(LEVELS) + len(self.save["custom"]) - 1)
        self._record_recent(code_text)
        self.store_save()
        return lv, None

    def _import_file(self, text):
        """Import a level from file contents: an ORBITAL1: code, or a
        raw JSON level dict (re-encoded as a code first, so it goes
        through the same validation). Returns (level, None) or
        (None, error)."""
        s = "".join(str(text).split())
        if s.startswith(LEVEL_CODE_PREFIX):
            return self._import_code(s)
        try:
            data = json.loads(text)
        except Exception:
            return None, ("That file doesn't contain an Orbital level "
                          "code or level data.")
        if not isinstance(data, dict):
            return None, "That file doesn't contain a level."
        raw = json.dumps(data, separators=(",", ":"),
                         sort_keys=True).encode("utf-8")
        code = LEVEL_CODE_PREFIX + base64.urlsafe_b64encode(
            zlib.compress(raw, 9)).decode("ascii")
        return self._import_code(code)

    def _delete_custom(self, idx):
        """Delete the custom level at global index idx. Records keyed
        by level index shift down so they stay with their level, and
        the open level moves to a sensible neighbour if it was the
        one deleted or one after it. Deleting refunds orbytes once
        the level is gone."""
        start = len(LEVELS)
        name = self.save["custom"][idx - start]["name"]
        del self.save["custom"][idx - start]
        for field in ("stars", "cores", "flybys", "ghost", "times"):
            shifted = {}
            for k, v in self.save[field].items():
                ki = int(k)
                if ki < idx:
                    shifted[k] = v
                elif ki > idx:
                    shifted[str(ki - 1)] = v
            self.save[field] = shifted
        self.save["orbytes"] = int(self.save.get("orbytes", 0)) \
            + DELETE_LEVEL_REFUND
        self._bump_stat("orbytes_earned", DELETE_LEVEL_REFUND)
        self.store_save()
        if self.mode != "editor" and self.level_i >= idx:
            if self.level_i > idx:
                # the open level slid down one slot with the deletion
                self.load_level(self.level_i - 1)
            else:
                # the open level was the deleted one: show its neighbour
                self.load_level(min(idx, len(self.all_levels()) - 1))
        # set after any load_level, which overwrites the message
        self.message = (f"Deleted '{name}' - +{DELETE_LEVEL_REFUND} "
                        "orbytes.")

    def paste_level_dialog(self):
        """Ask for a share code and import it as a saved custom level."""
        if self.mode == "editor":
            self.message = "Exit the editor first to paste a level."
            return
        win = self._dialog_window("paste")
        if win is None:
            return
        win.title("Paste level")
        win.resizable(False, False)
        win.configure(bg="#0b1020")
        tk.Label(win, bg="#0b1020", fg=COLORS["text"],
                 font=("Consolas", self.FS(11), "bold"),
                 text="Paste a level code").pack(padx=14, pady=(12, 2))
        txt = tk.Text(win, width=62, height=5, wrap="char",
                      bg="#16213c", fg=COLORS["text"], relief="flat",
                      font=("Consolas", self.FS(9)),
                      insertbackground="#dbe7ff")
        txt.pack(padx=14, pady=8)
        status = tk.Label(win, bg="#0b1020", fg=COLORS["danger"],
                          font=("Consolas", self.FS(10)),
                          wraplength=int(430 * self.S), justify="left",
                          text="")
        status.pack(padx=14)

        recents = list(self.save.get("recent_codes", []))

        def do_import(code_text=None):
            if code_text is None:
                code_text = txt.get("1.0", "end")
            lv, err = self._import_code(code_text)
            if err:
                status.config(text=err)
                return
            if lv is None:
                return
            win.destroy()
            idx = len(LEVELS) + len(self.save["custom"]) - 1
            self.load_level(idx)
            self.message = (f"Imported '{lv['name']}' - "
                            f"{IMPORT_LEVEL_COST} orbytes - it now lives "
                            "after the campaign in the pager.")
            self.sync_ui()

        if recents:
            tk.Label(win, bg="#0b1020", fg=COLORS["dim"],
                     font=("Consolas", self.FS(10)),
                     text="Recent codes (double-click to import):"
                     ).pack(padx=14, anchor="w")
            recent_lb = tk.Listbox(win, width=62, height=min(4,
                                                             len(recents)),
                                   bg="#16213c", fg=COLORS["text"],
                                   selectbackground="#2a4a7a",
                                   relief="flat",
                                   font=("Consolas", self.FS(9)),
                                   takefocus=0)
            for code in recents:
                recent_lb.insert("end", code[:48] + ("..." if len(code) > 48
                                                     else ""))
            recent_lb.pack(padx=14, pady=(2, 4))

            def import_recent(_event):
                sel = recent_lb.curselection()
                if sel:
                    do_import(recents[sel[0]])

            recent_lb.bind("<Double-Button-1>", import_recent)

        row = tk.Frame(win, bg="#0b1020")
        row.pack(pady=(2, 12))
        tk.Button(row, text="Import level", command=do_import,
                  bg="#16213c", fg=COLORS["text"],
                  activebackground="#22335c", relief="flat", padx=12,
                  pady=4, takefocus=0).pack(side="left", padx=4)
        tk.Button(row, text="Cancel", command=win.destroy, bg="#16213c",
                  fg=COLORS["text"], activebackground="#22335c",
                  relief="flat", padx=12, pady=4,
                  takefocus=0).pack(side="left", padx=4)
        self._fit_dialog(win)
        txt.focus_set()

    def levels_dialog(self):
        """Level select grid: every campaign mission with its stars,
        locked ones greyed out, the open mission highlighted.
        Custom levels live only in My levels, never here."""
        if self.mode == "editor":
            self.message = "Exit the editor first to pick a level."
            return
        win = self._dialog_window("levels")
        if win is None:
            return
        win.title("Levels")
        win.resizable(False, False)
        win.configure(bg="#0b1020")
        total_stars, max_stars, total_cores, max_cores = \
            self.campaign_totals()
        tk.Label(win, bg="#0b1020", fg=COLORS["text"],
                 font=("Consolas", self.FS(11), "bold"),
                 text="Levels").pack(padx=14, pady=(12, 2))
        tk.Label(win, bg="#0b1020", fg=COLORS["dim"],
                 font=("Consolas", self.FS(10)),
                 text=f"{total_stars}/{max_stars} stars · "
                      f"{total_cores}/{max_cores} cores").pack(pady=(0, 8))
        grid = tk.Frame(win, bg="#0b1020")
        grid.pack(padx=14)
        cols = 10
        for i, _lv in enumerate(LEVELS):
            stars = int(self.save["stars"].get(str(i), 0))
            locked = i > self.save["unlocked"]
            cell = tk.Button(grid, width=7, takefocus=0,
                             text=f"{i + 1}\n{'★' * stars}"
                                  f"{'☆' * (3 - stars)}",
                             font=("Consolas", self.FS(10)),
                             bg="#2a4a7a" if i == self.level_i
                             else "#16213c",
                             fg=COLORS["dim"] if locked else COLORS["text"],
                             activebackground="#22335c", relief="flat",
                             padx=2, pady=2,
                             command=lambda idx=i: (win.destroy(),
                                                    self.goto(idx)))
            if locked:
                cell.config(state="disabled")
            cell.grid(row=i // cols, column=i % cols, padx=2, pady=2)
        self._fit_dialog(win)

    def stats_dialog(self):
        """Lifetime stats page: campaign totals plus the counters
        tracked in save["stats"]."""
        win = self._dialog_window("stats")
        if win is None:
            return
        win.title("Stats")
        win.resizable(False, False)
        win.configure(bg="#0b1020")
        tk.Label(win, bg="#0b1020", fg=COLORS["text"],
                 font=("Consolas", self.FS(11), "bold"),
                 text="Stats").pack(padx=14, pady=(12, 2))
        total_stars, max_stars, total_cores, max_cores = \
            self.campaign_totals()
        done = sum(1 for i in range(len(LEVELS))
                   if int(self.save["stars"].get(str(i), 0)) >= 1)
        st = self.save.get("stats", {})
        lines = [
            f"Missions completed: {done}/{len(LEVELS)}",
            f"Stars: {total_stars}/{max_stars}",
            f"Cores: {total_cores}/{max_cores}",
            f"Orbytes: {int(self.save.get('orbytes', 0))}",
            "",
            f"Flights: {int(st.get('flights', 0))}",
            f"Wins: {int(st.get('wins', 0))}",
            f"Crashes: {int(st.get('crashes', 0))}",
            f"Lost in space: {int(st.get('lost', 0))}",
            f"Out of time: {int(st.get('timeouts', 0))}",
            f"Cores collected: {int(st.get('cores', 0))}",
            f"Burns fired: {int(st.get('burns', 0))}",
            f"Orbytes earned: {int(st.get('orbytes_earned', 0))}",
            f"Orbytes spent: {int(st.get('orbytes_spent', 0))}",
        ]
        tk.Label(win, bg="#0b1020", fg=COLORS["text"],
                 font=("Consolas", self.FS(10)),
                 text="\n".join(lines), justify="left").pack(
                     padx=14, pady=(0, 12))
        self._fit_dialog(win)

    def backup_save(self):
        """Copy orbital_save.json into a backups folder next to the
        exe, timestamped so old backups are never overwritten."""
        self.store_save()
        folder = os.path.join(os.path.dirname(
            os.path.abspath(SAVE_FILE)), "backups")
        try:
            os.makedirs(folder, exist_ok=True)
            stamp = time.strftime("%Y%m%d-%H%M%S")
            dest = os.path.join(folder, f"orbital_save-{stamp}.json")
            n = 2
            while os.path.exists(dest):
                dest = os.path.join(
                    folder, f"orbital_save-{stamp}-{n}.json")
                n += 1
            shutil.copy2(SAVE_FILE, dest)
            self.message = (f"Backup saved: backups{os.sep}"
                            f"{os.path.basename(dest)}")
        except OSError:
            self.message = ("Backup failed - could not write the "
                            "backups folder.")

    def my_levels_dialog(self):
        """Manage saved custom levels: play, edit, share, rename or
        delete one, or save one to / load one from a file."""
        if self.mode == "editor":
            self.message = "Exit the editor first to manage your levels."
            return
        win = self._dialog_window("my_levels")
        if win is None:
            return
        win.title("My levels")
        win.resizable(False, False)
        win.configure(bg="#0b1020")
        tk.Label(win, bg="#0b1020", fg=COLORS["text"],
                 font=("Consolas", self.FS(11), "bold"),
                 text="My levels").pack(padx=14, pady=(12, 2))
        search_var = tk.StringVar()
        search_row = tk.Frame(win, bg="#0b1020")
        search_row.pack(padx=14, pady=(0, 4))
        tk.Label(search_row, bg="#0b1020", fg=COLORS["dim"],
                 font=("Consolas", self.FS(10)),
                 text="Search:").pack(side="left")
        search = tk.Entry(search_row, width=48, bg="#16213c",
                          fg=COLORS["text"], insertbackground="#dbe7ff",
                          relief="flat", font=("Consolas", self.FS(10)),
                          textvariable=search_var)
        search.pack(side="left", padx=(4, 0))
        body = tk.Frame(win, bg="#0b1020")
        body.pack(padx=14)
        lb = tk.Listbox(body, width=56, height=8, bg="#16213c",
                        fg=COLORS["text"], selectbackground="#2a4a7a",
                        relief="flat", font=("Consolas", self.FS(10)),
                        takefocus=0, exportselection=False)
        lb.pack(side="left")
        scroll = tk.Scrollbar(body, command=lb.yview)
        scroll.pack(side="left", fill="y")
        lb.config(yscrollcommand=scroll.set)
        empty = tk.Label(win, bg="#0b1020", fg=COLORS["dim"],
                         font=("Consolas", self.FS(10)),
                         text="No saved levels yet - press New level "
                              "below to build one.")
        nomatch = tk.Label(win, bg="#0b1020", fg=COLORS["dim"],
                           font=("Consolas", self.FS(10)),
                           text="No levels match the search.")

        # shown[row] is the custom index of listbox row `row`: the
        # search filter hides rows, so the row is never the index.
        shown = []
        # The empty/no-match labels sit between the list and the
        # button rows. They are packed and forgotten as the search
        # changes, which happens after _fit_dialog has sized this
        # non-resizable window - so a label packed late must go
        # before the buttons (not after them) and the window must
        # be refit, or it is clipped out of sight.
        _label_state = [None]   # which label refresh last showed
        _fitted = [False]       # _fit_dialog has run at least once
        _btn_row = [None]       # first button row, once built

        def selected():
            """Custom index of the selected row, or None."""
            sel = lb.curselection()
            if not sel:
                return None
            row = sel[0]
            return shown[row] if row < len(shown) else None

        def refresh():
            q = search_var.get().strip().lower()
            prev = selected()
            prev_row = (lb.curselection()[0]
                        if lb.curselection() else None)
            lb.delete(0, "end")
            shown.clear()
            for i, lv in enumerate(self.save["custom"]):
                if q and q not in lv["name"].lower():
                    continue
                shown.append(i)
                gi = len(LEVELS) + i
                stars = self.save["stars"].get(str(gi), 0)
                got = int(self.save["cores"].get(str(gi), 0))
                total = len(lv.get("cores", []))
                line = (f"{lv['name']}  -  {stars}*  "
                        f"{got}/{total} cores")
                best = self.save.get("times", {}).get(str(gi))
                if best is not None:
                    line += f"  {float(best):.1f}s"
                lb.insert("end", line)
            if not self.save["custom"]:
                vis = "empty"
            elif not shown:
                vis = "nomatch"
            else:
                vis = None
            if vis != _label_state[0]:
                _label_state[0] = vis
                empty.pack_forget()
                nomatch.pack_forget()
                if vis is not None:
                    lab = empty if vis == "empty" else nomatch
                    if _btn_row[0] is not None:
                        lab.pack(padx=14, pady=4, before=_btn_row[0])
                    else:
                        lab.pack(padx=14, pady=4)
                if _fitted[0]:
                    self._fit_dialog(win)
            if prev is not None and prev in shown:
                lb.selection_set(shown.index(prev))
            elif shown and prev_row is not None:
                lb.selection_set(min(prev_row, len(shown) - 1))

        refresh()
        # A variable trace (not a KeyRelease binding): it fires on
        # every change - typing, paste, or a programmatic set - and
        # keeps working when the entry never sees key events.
        search_var.trace_add("write", lambda *_a: refresh())

        def go_play():
            i = selected()
            if i is None:
                return
            win.destroy()
            self.load_level(len(LEVELS) + i)
            self.sync_ui()

        def go_edit():
            i = selected()
            if i is None:
                return
            win.destroy()
            self.load_level(len(LEVELS) + i)
            self.enter_editor()

        def go_new():
            win.destroy()
            self.new_level_editor()

        def go_share():
            i = selected()
            if i is None:
                return
            win.destroy()
            self.load_level(len(LEVELS) + i)
            self.share_level()

        def go_rename():
            i = selected()
            if i is None:
                return
            lv = self.save["custom"][i]
            dlg = self._dialog_window("my_levels_rename", parent=win)
            if dlg is None:
                return
            dlg.title("Rename level")
            dlg.resizable(False, False)
            dlg.configure(bg="#0b1020")
            tk.Label(dlg, bg="#0b1020", fg=COLORS["text"],
                     font=("Consolas", self.FS(11), "bold"),
                     text="Rename level").pack(padx=14, pady=(12, 2))
            entry = tk.Entry(dlg, width=32, bg="#16213c",
                             fg=COLORS["text"],
                             insertbackground="#dbe7ff", relief="flat",
                             font=("Consolas", self.FS(10)))
            entry.insert(0, lv["name"])
            entry.pack(padx=14, pady=8)
            entry.select_range(0, "end")
            entry.focus_set()
            err = tk.Label(dlg, bg="#0b1020", fg=COLORS["danger"],
                           font=("Consolas", self.FS(10)))
            err.pack()

            def do_rename(_event=None):
                name = entry.get().strip()[:60]
                if name:
                    unique = self._unique_custom_name(name, exclude=i)
                    if unique is None:
                        err.config(
                            text="That name is taken and adding ' (1)' "
                                 "would pass 60 characters.")
                        return
                    lv["name"] = unique
                    self.store_save()
                    refresh()
                    self.sync_ui()
                dlg.destroy()

            entry.bind("<Return>", do_rename)
            btns = tk.Frame(dlg, bg="#0b1020")
            btns.pack(pady=(0, 12))
            tk.Button(btns, text="Rename", command=do_rename, bg="#16213c",
                      fg=COLORS["text"], activebackground="#22335c",
                      relief="flat", padx=12, pady=4,
                      takefocus=0).pack(side="left", padx=4)
            tk.Button(btns, text="Cancel", command=dlg.destroy,
                      bg="#16213c", fg=COLORS["text"],
                      activebackground="#22335c", relief="flat", padx=12,
                      pady=4, takefocus=0).pack(side="left", padx=4)
            self._fit_dialog(dlg)
            self._grab_dialog(dlg)

        def go_delete():
            i = selected()
            if i is None:
                return
            lv = self.save["custom"][i]
            if not messagebox.askyesno(
                    "Delete saved level",
                    f"Delete '{lv['name']}'?\n\nYou get "
                    f"{DELETE_LEVEL_REFUND} orbytes back.\n"
                    "This cannot be undone."):
                return
            self._delete_custom(len(LEVELS) + i)
            refresh()
            self.sync_ui()

        def go_save_file():
            i = selected()
            if i is None:
                return
            lv = self.save["custom"][i]
            safe = "".join(ch if ch.isalnum() or ch in " -_"
                           else "_" for ch in lv["name"]).strip() or "level"
            path = filedialog.asksaveasfilename(
                defaultextension=".orbital",
                filetypes=[("Orbital level", "*.orbital"),
                           ("All files", "*.*")],
                initialfile=f"{safe}.orbital")
            if not path:
                return
            try:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(level_to_code(lv))
            except OSError as exc:
                messagebox.showerror("Save level",
                                     f"Could not save the file:\n{exc}")
                return
            self.message = (f"Saved '{lv['name']}' to "
                            f"{os.path.basename(path)}.")
            self.sync_ui()

        def go_load_file():
            path = filedialog.askopenfilename(
                filetypes=[("Orbital level", "*.orbital"),
                           ("JSON", "*.json"),
                           ("All files", "*.*")])
            if not path:
                return
            try:
                with open(path, "r", encoding="utf-8") as fh:
                    text = fh.read()
            except OSError as exc:
                messagebox.showerror("Load level",
                                     f"Could not read the file:\n{exc}")
                return
            lv, err = self._import_file(text)
            if err:
                messagebox.showerror("Load level", err)
                return
            if lv is None:
                return
            refresh()
            self.message = (f"Imported '{lv['name']}' - "
                            f"{IMPORT_LEVEL_COST} orbytes - it now lives "
                            "after the campaign in the pager.")
            self.sync_ui()

        row = tk.Frame(win, bg="#0b1020")
        _btn_row[0] = row
        row.pack(pady=(6, 2))
        for text, cmd in (("Play", go_play), ("Edit", go_edit),
                          ("New level", go_new), ("Share", go_share),
                          ("Rename", go_rename),
                          ("Delete (+100 orbytes)", go_delete)):
            tk.Button(row, text=text, command=cmd, bg="#16213c",
                      fg=COLORS["text"], activebackground="#22335c",
                      relief="flat", padx=12, pady=4,
                      takefocus=0).pack(side="left", padx=4)
        row2 = tk.Frame(win, bg="#0b1020")
        row2.pack(pady=(2, 12))
        tk.Button(row2, text="Save to file", command=go_save_file,
                  bg="#16213c", fg=COLORS["text"],
                  activebackground="#22335c", relief="flat", padx=12,
                  pady=4, takefocus=0).pack(side="left", padx=4)
        tk.Button(row2, text="Load from file", command=go_load_file,
                  bg="#16213c", fg=COLORS["text"],
                  activebackground="#22335c", relief="flat", padx=12,
                  pady=4, takefocus=0).pack(side="left", padx=4)
        tk.Button(row2, text="Close", command=win.destroy, bg="#16213c",
                  fg=COLORS["text"], activebackground="#22335c",
                  relief="flat", padx=12, pady=4,
                  takefocus=0).pack(side="left", padx=4)
        self._fit_dialog(win)
        _fitted[0] = True

    def rewards_dialog(self):
        """Orbytes shop (probe colors 100, trail colors 50, particle
        colors 25, probe shapes 200 orbytes each) and the
        achievements list. Orbytes come from campaign wins - more
        stars and later missions pay more, and replays count."""
        win, body, buttons = self._scrollable_dialog("rewards")
        if win is None:
            return
        win.title("Rewards")
        win.resizable(False, False)

        def build():
            for w in body.winfo_children():
                w.destroy()
            orbytes = int(self.save.get("orbytes", 0))
            tk.Label(body, bg="#0b1020", fg=COLORS["text"],
                     font=("Consolas", self.FS(12), "bold"),
                     text=f"Orbytes: {orbytes}").pack(anchor="w")
            tk.Label(body, bg="#0b1020", fg=COLORS["dim"],
                     font=("Consolas", self.FS(10)),
                     text="Win campaign missions to earn orbytes - "
                          "more stars and later missions pay more, "
                          "and replays count."
                     ).pack(anchor="w", pady=(0, 8))
            tk.Label(body, bg="#0b1020", fg=COLORS["text"],
                     font=("Consolas", self.FS(11), "bold"),
                     text="Probe colors").pack(anchor="w")
            status = tk.Label(body, bg="#0b1020", fg=COLORS["dim"],
                              font=("Consolas", self.FS(10)))
            owned = set(self.save.get("colors", []))
            current = self.probe_color()
            grid = tk.Frame(body, bg="#0b1020")
            grid.pack(anchor="w", pady=(2, 4))
            # the default gold is free and always available
            entries = [("Gold", COLORS["probe"], True)] + \
                [(name, hexv, name in owned)
                 for name, hexv in PROBE_COLORS]

            def buy(name, hexv, is_owned):
                if is_owned:
                    self.save["probe_color"] = hexv
                    self.store_save()
                    self._apply_probe_color()
                    build()
                    return
                if int(self.save.get("orbytes", 0)) < COLOR_COST:
                    status.config(
                        text=f"Not enough orbytes - {name} costs "
                             f"{COLOR_COST}. Win campaign missions.",
                        fg=COLORS["danger"])
                    return
                self.save["orbytes"] = int(self.save.get("orbytes", 0)) \
                    - COLOR_COST
                self._bump_stat("orbytes_spent", COLOR_COST)
                owned = set(self.save.get("colors", []))
                owned.add(name)
                self.save["colors"] = sorted(owned)
                self.save["probe_color"] = hexv
                self.store_save()
                self._apply_probe_color()
                build()

            for i, (name, hexv, is_owned) in enumerate(entries):
                cell = tk.Frame(grid, bg="#0b1020")
                cell.grid(row=i // 4, column=i % 4, padx=6, pady=4)
                tk.Label(cell, bg=hexv, width=4, height=2,
                         relief="flat").pack()
                if is_owned:
                    label = "Selected" if hexv == current else "Select"
                else:
                    label = f"Buy · {COLOR_COST}"
                tk.Button(cell, text=f"{name}\n{label}",
                          command=lambda n=name, h=hexv, o=is_owned:
                          buy(n, h, o),
                          bg="#16213c", fg=COLORS["text"],
                          activebackground="#22335c", relief="flat",
                          padx=6, pady=2, takefocus=0).pack(pady=(2, 0))
            status.pack(anchor="w")

            def shop_section(title, cost, owned_key, color_key, apply_fn):
                tk.Label(body, bg="#0b1020", fg=COLORS["text"],
                         font=("Consolas", self.FS(11), "bold"),
                         text=title).pack(anchor="w", pady=(8, 0))
                owned = set(self.save.get(owned_key, []))
                current = self.save.get(color_key, COLORS["probe"])
                grid = tk.Frame(body, bg="#0b1020")
                grid.pack(anchor="w", pady=(2, 4))
                entries = [("Gold", COLORS["probe"], True)] + \
                    [(name, hexv, name in owned)
                     for name, hexv in PROBE_COLORS]

                def buy2(name, hexv, is_owned):
                    if is_owned:
                        self.save[color_key] = hexv
                        self.store_save()
                        apply_fn()
                        build()
                        return
                    if int(self.save.get("orbytes", 0)) < cost:
                        status.config(
                            text=f"Not enough orbytes - {name} costs "
                                 f"{cost}. Win campaign missions.",
                            fg=COLORS["danger"])
                        return
                    self.save["orbytes"] = \
                        int(self.save.get("orbytes", 0)) - cost
                    self._bump_stat("orbytes_spent", cost)
                    owned = set(self.save.get(owned_key, []))
                    owned.add(name)
                    self.save[owned_key] = sorted(owned)
                    self.save[color_key] = hexv
                    self.store_save()
                    apply_fn()
                    build()

                for i, (name, hexv, is_owned) in enumerate(entries):
                    cell = tk.Frame(grid, bg="#0b1020")
                    cell.grid(row=i // 4, column=i % 4, padx=6, pady=4)
                    tk.Label(cell, bg=hexv, width=4, height=2,
                             relief="flat").pack()
                    if is_owned:
                        label = "Selected" if hexv == current else "Select"
                    else:
                        label = f"Buy · {cost}"
                    tk.Button(cell, text=f"{name}\n{label}",
                              command=lambda n=name, h=hexv, o=is_owned:
                              buy2(n, h, o),
                              bg="#16213c", fg=COLORS["text"],
                              activebackground="#22335c", relief="flat",
                              padx=6, pady=2, takefocus=0).pack(pady=(2, 0))

            shop_section("Trail colors", TRAIL_COST, "trail_colors",
                         "trail_color", self._apply_trail_color)
            shop_section("Particle colors", PARTICLE_COST,
                         "particle_colors", "particle_color",
                         self._apply_particle_color)
            # Probe shapes: the default Circle is free and always
            # available; the other seven cost SHAPE_COST orbytes
            # each. A shape is a player setting - it changes how
            # the probe looks in flight and in the preview below,
            # never the level, so it stays out of share codes.
            tk.Label(body, bg="#0b1020", fg=COLORS["text"],
                     font=("Consolas", self.FS(11), "bold"),
                     text="Probe shapes").pack(anchor="w", pady=(8, 0))
            owned_shapes = set(self.save.get("probe_shapes", []))
            current_shape = self.probe_shape()
            sgrid = tk.Frame(body, bg="#0b1020")
            sgrid.pack(anchor="w", pady=(2, 4))

            def buy_shape(name, is_owned):
                if is_owned:
                    self.save["probe_shape"] = name
                    self.store_save()
                    self._apply_probe_shape()
                    build()
                    return
                if int(self.save.get("orbytes", 0)) < SHAPE_COST:
                    status.config(
                        text=f"Not enough orbytes - {name} costs "
                             f"{SHAPE_COST}. Win campaign missions.",
                        fg=COLORS["danger"])
                    return
                self.save["orbytes"] = \
                    int(self.save.get("orbytes", 0)) - SHAPE_COST
                self._bump_stat("orbytes_spent", SHAPE_COST)
                owned = set(self.save.get("probe_shapes", []))
                owned.add(name)
                self.save["probe_shapes"] = sorted(owned)
                self.save["probe_shape"] = name
                self.store_save()
                self._apply_probe_shape()
                build()

            for i, name in enumerate(PROBE_SHAPES):
                is_owned = name == "Circle" or name in owned_shapes
                cell = tk.Frame(sgrid, bg="#0b1020")
                cell.grid(row=i // 4, column=i % 4, padx=6, pady=4)
                pv = tk.Canvas(cell, width=36, height=28, bg="#16213c",
                               highlightthickness=0)
                pv.pack()
                if name == "Circle":
                    pv.create_oval(12, 4, 24, 24,
                                   fill=self.probe_color(),
                                   outline="#fff3c4")
                else:
                    pts = probe_shape_points(name, 18, 14, 10)
                    pv.create_polygon(*pts, fill=self.probe_color(),
                                      outline="#fff3c4")
                if is_owned:
                    label = "Selected" if name == current_shape \
                        else "Select"
                else:
                    label = f"Buy · {SHAPE_COST}"
                tk.Button(cell, text=f"{name}\n{label}",
                          command=lambda n=name, o=is_owned:
                          buy_shape(n, o),
                          bg="#16213c", fg=COLORS["text"],
                          activebackground="#22335c", relief="flat",
                          padx=6, pady=2, takefocus=0).pack(pady=(2, 0))
            tk.Label(body, bg="#0b1020", fg=COLORS["text"],
                     font=("Consolas", self.FS(11), "bold"),
                     text="Achievements").pack(anchor="w", pady=(8, 0))
            unlocked = self.save.get("achievements", {})
            for key, title, desc in ACHIEVEMENTS:
                mark = "★" if key in unlocked else "☆"
                col = COLORS["station"] if key in unlocked \
                    else COLORS["dim"]
                tk.Label(body, bg="#0b1020", fg=col,
                         font=("Consolas", self.FS(10)),
                         text=f"{mark} {title} - {desc}"
                         ).pack(anchor="w")

        build()
        tk.Button(buttons, text="Close", command=win.destroy, bg="#16213c",
                  fg=COLORS["text"], activebackground="#22335c",
                  relief="flat", padx=12, pady=4,
                  takefocus=0).pack(pady=(0, 12))
        self._fit_dialog(win)

    def clear_ghost(self):
        """Remove the saved best-run ghost line for the open level.
        The line is just a visual guide - clearing it changes nothing
        else, and the next docked run that beats the old mark records
        a fresh ghost as usual."""
        if self.mode == "editor":
            return
        key = str(self.level_i)
        if key in self.save["ghost"]:
            del self.save["ghost"][key]
            self.store_save()
            self.message = "Ghost cleared for this level."
        else:
            self.message = "This level has no ghost to clear."
        self.sync_ui()

    def delete_saved_level(self):
        """Delete the user-made level that is currently open. Only
        levels saved from the editor can be deleted - campaign levels
        and session levels (Random / playtest) cannot. Records keyed
        by level index shift down so they stay with their level."""
        if self.mode == "editor":
            return
        start = len(LEVELS)
        if not (start <= self.level_i < start + len(self.save["custom"])):
            self.message = ("Open one of your saved levels in the pager "
                            "first - only those can be deleted.")
            self.sync_ui()
            return
        name = self.lv["name"]
        if not messagebox.askyesno(
                "Delete saved level",
                f"Delete '{name}'?\n\nYou get "
                f"{DELETE_LEVEL_REFUND} orbytes back.\n"
                "This cannot be undone."):
            return
        gone = self.level_i
        self._delete_custom(gone)
        self.sync_ui()

    def editor_clear(self):
        # a clear that changes nothing costs no undo step: a
        # blank canvas cleared again is a no-op, so snapshot
        # first and push only when the content differs
        before = self._ed_snapshot() \
            if self.editor is not None else None
        keep_idx = self.editor.get("custom_idx") \
            if self.editor and self.mode == "editor" else None
        self.editor = self._fresh_editor({
            "start": (80, 300), "target": (880, 300),
            "planets": [{"x": 480, "y": 300, "r": 30,
                         "color": PLANET_COLORS[0], "label": "P1"}],
            "cores": [], "wormholes": [], "barriers": []})
        # same as enter_editor: a fresh editor means fresh box
        # tracking, or the old editor's keys collide with the new
        # one's same-index items and commit stale box values
        self._ed_box_synced = {}
        self.editor["_src_idx"] = (len(LEVELS) + keep_idx) \
            if keep_idx is not None else None
        # The playtest slot is NOT reset here: clearing only wipes
        # the canvas, so a playtest from before the Clear still
        # belongs to this edit - the next playtest reuses its slot
        # and Save deletes it. Resetting it orphaned the temp level
        # in the pager after Clear + Save.
        if keep_idx is not None:
            # clearing while editing a saved custom wipes the canvas,
            # not the level itself: its slot, name, par and burns
            # stay, so Save updates it in place instead of appending
            # a copy. (A brand-new level has no slot - it still gets
            # blank fields below. The mode check is what tells the
            # two apart: the Clear button only exists in the editor,
            # while New level reaches here from play mode.)
            self.editor["custom_idx"] = keep_idx
            self.ed_dirty = True
            if before is not None:
                self._ed_push_if_changed(before)
            return
        # a blank level gets blank fields: leaving the old level's
        # name / par / burns in place made Clear save under the
        # old level's identity
        self.ed_name.delete(0, "end")
        self.ed_sub.delete(0, "end")
        self._box_set_text(self.ed_par, "par", "2")
        self._box_set_text(self.ed_burns, "burns", "4")
        self._box_set_text(self.ed_time, "time", "25")
        self._box_set_text(self.ed_probes, "probes", "1")
        self._box_set_text(self.ed_probe_par, "probe_par", "1")
        self.ed_probe_mode.set("One at a time")
        self.ed_dirty = True
        if before is not None:
            self._ed_push_if_changed(before)

    def rename_planet(self):
        """Rename the selected planet or barrier (editor). The label
        is what the play field shows under a planet, or at a
        barrier's center, and it travels with the level through
        save / playtest / share. Only one item may be selected:
        with several selected, the Rename button stays disabled
        and this does nothing."""
        ed = self.editor
        if ed is None or len(ed.get("sel") or []) != 1:
            return
        kind, idx = ed["sel"][0]
        if kind not in ("planet", "barrier"):
            return
        lst = ed["planets"] if kind == "planet" else ed["barriers"]
        if idx >= len(lst):
            return
        what = "planet" if kind == "planet" else "barrier"
        item = lst[idx]
        cur = item["label"] if kind == "planet" else (
            item.get("label", "") if isinstance(item, dict) else "")
        win = self._dialog_window("rename_planet")
        if win is None:
            return
        win.title(f"Rename {what}")
        win.resizable(False, False)
        win.configure(bg="#0b1020")
        tk.Label(win, bg="#0b1020", fg=COLORS["text"],
                 font=("Consolas", self.FS(11), "bold"),
                 text=f"Rename {what}").pack(padx=14, pady=(12, 2))
        entry = tk.Entry(win, width=24, bg="#16213c", fg=COLORS["text"],
                         insertbackground="#dbe7ff", relief="flat",
                         font=("Consolas", self.FS(10)))
        entry.insert(0, cur)
        entry.pack(padx=14, pady=8)
        entry.select_range(0, "end")
        entry.focus_set()

        def do_rename(_event=None):
            name = entry.get().strip()[:18]
            if name and name != cur:
                self.ed_push_undo()
                if kind == "planet":
                    item["label"] = name
                elif isinstance(item, dict):
                    item["label"] = name
                else:
                    # a plain polygon barrier becomes a dict to
                    # carry the name - the label has nowhere else
                    # to live
                    ed["barriers"][idx] = {
                        "poly": [list(q) for q in item],
                        "label": name}
                self.ed_dirty = True
            win.destroy()

        entry.bind("<Return>", do_rename)
        btns = tk.Frame(win, bg="#0b1020")
        btns.pack(pady=(0, 12))
        tk.Button(btns, text="Rename", command=do_rename, bg="#16213c",
                  fg=COLORS["text"], activebackground="#22335c",
                  relief="flat", padx=12, pady=4,
                  takefocus=0).pack(side="left", padx=4)
        tk.Button(btns, text="Cancel", command=win.destroy, bg="#16213c",
                  fg=COLORS["text"], activebackground="#22335c",
                  relief="flat", padx=12, pady=4,
                  takefocus=0).pack(side="left", padx=4)
        self._fit_dialog(win)
        self._grab_dialog(win)

    @staticmethod
    def _ed_sync_orbit_pos(p):
        """An editor planet's x/y always holds its position at t=0,
        so hit tests and drawing work the same for orbiting planets."""
        orb = p.get("orbit")
        if orb:
            p["x"] = round(orb["cx"] + math.cos(orb["phase"])
                           * orb["radius"])
            p["y"] = round(orb["cy"] + math.sin(orb["phase"])
                           * orb["radius"])

    def _ed_core_numbered_toggled(self):
        """Toggle the selected core's numbered flag (undo-aware):
        ticking numbers it next in sequence - one past the highest
        number in use (1 when none are numbered); unticking removes
        its number and leaves the others alone (gaps are fine, the
        next core ticked takes max+1 again). A plain [x, y] core
        becomes a dict carrying the number, and un-numbering a bare
        dict core turns it back into a plain list. Numbering by hand
        on a core_order level converts the level to explicit numbers
        (the stamped numbers already say 1..N), so the toggle does
        what it shows instead of fighting the flag."""
        ed = self.editor
        if ed is None:
            return
        sel = self._ed_primary_sel()
        if sel is None or sel[0] != "core" \
                or sel[1] >= len(ed["cores"]):
            return
        i = sel[1]
        entry = ed["cores"][i]
        if _core_numbered(entry):
            self.ed_push_undo()
            entry.pop("numbered", None)
            if set(entry) <= {"x", "y"}:
                ed["cores"][i] = [entry["x"], entry["y"]]
        else:
            nums = _ordered_core_numbers(
                ed["cores"], bool(ed.get("core_order", False)))
            used = set(nums.values())
            nxt = (max(used) + 1) if used else 1
            if nxt > 24:
                nxt = next((n for n in range(1, 25)
                            if n not in used), None)
                if nxt is None:
                    return
            self.ed_push_undo()
            if isinstance(entry, dict):
                entry["numbered"] = nxt
            else:
                ed["cores"][i] = {"x": entry[0], "y": entry[1],
                                  "numbered": nxt}
        ed["core_order"] = False
        self.ed_dirty = True

    def _ed_number_all_cores(self):
        """Number every core 1..N in list order, overwriting any
        per-core numbers (undo-aware). A core_order level becomes
        explicit numbers, which say the same thing."""
        ed = self.editor
        if ed is None or not ed["cores"]:
            return
        if not ed.get("core_order", False) and all(
                isinstance(c, dict) and c.get("numbered") == i + 1
                for i, c in enumerate(ed["cores"])):
            return   # already numbered 1..N: no change, no undo step
        self.ed_push_undo()
        ed["core_order"] = False
        for i, entry in enumerate(ed["cores"]):
            if isinstance(entry, dict):
                entry["numbered"] = i + 1
            else:
                ed["cores"][i] = {"x": entry[0], "y": entry[1],
                                  "numbered": i + 1}
        self.ed_dirty = True

    def _ed_clear_core_numbers(self):
        """Remove every core's number - and clear the level's
        core_order flag if set, or the button would visibly do
        nothing on an old core_order level (undo-aware). A bare
        dict core turns back into a plain list."""
        ed = self.editor
        if ed is None:
            return
        if not ed.get("core_order", False) \
                and not any(_core_numbered(c) for c in ed["cores"]):
            return
        self.ed_push_undo()
        ed["core_order"] = False
        for i, entry in enumerate(ed["cores"]):
            if isinstance(entry, dict) and "numbered" in entry:
                entry.pop("numbered", None)
                if set(entry) <= {"x", "y"}:
                    ed["cores"][i] = [entry["x"], entry["y"]]
        self.ed_dirty = True

    def _ed_sync_core_numbered_box(self):
        """Show the selected core's numbered flag in the Numbered
        checkbox (called on every editor redraw, like the speed
        boxes). Greyed out unless a core is selected."""
        ed = self.editor
        if ed is None:
            return
        sel = self._ed_primary_sel()
        is_core = sel is not None and sel[0] == "core" \
            and sel[1] < len(ed["cores"])
        if is_core:
            self.ed_core_num_chk.config(state="normal")
            self.ed_core_num_var.set(
                _core_numbered(ed["cores"][sel[1]]))
        else:
            self.ed_core_num_var.set(False)
            self.ed_core_num_chk.config(state="disabled")

    def _ed_motion_target(self, kind):
        """The planet / pad / dock / barrier whose orbit or path the
        speed boxes edit: the thing the editor last selected or
        armed for motion (motion_sel), when it still has that motion.
        Returns the dict holding the motion, or None."""
        ed = self.editor
        if ed is None:
            return None
        ms = ed.get("motion_sel")
        if ms is None:
            return None
        where, idx = ms
        if where == "planet":
            if isinstance(idx, int) and idx < len(ed["planets"]):
                p = ed["planets"][idx]
                if kind in p:
                    return p
        elif where == "mover":
            # idx is ("start", i) or ("target", i)
            mkey, mi = idx
            lst = ed["starts"] if mkey == "start" else ed["targets"]
            if 0 <= mi < len(lst) and kind in lst[mi]:
                return lst[mi]
        elif where == "barrier":
            if isinstance(idx, int) and idx < len(ed["barriers"]):
                b = ed["barriers"][idx]
                if isinstance(b, dict) and kind in b:
                    return b
        elif where == "core":
            if isinstance(idx, int) and idx < len(ed["cores"]):
                c = ed["cores"][idx]
                if isinstance(c, dict) and kind in c:
                    return c
        elif where == "fuel":
            if isinstance(idx, int) and idx < len(ed["fuel"]):
                f = ed["fuel"][idx]
                if isinstance(f, dict) and kind in f:
                    return f
        elif where == "wormhole":
            # idx is (i, "a") or (i, "b") - the armed mouth
            if isinstance(idx, tuple) and len(idx) == 2:
                i, mouth = idx
                if isinstance(i, int) and i < len(ed["wormholes"]):
                    w = ed["wormholes"][i]
                    if isinstance(w, dict):
                        mv = w.get(mouth)
                        if isinstance(mv, dict) and kind in mv:
                            return mv
        return None

    # Typeable-box helpers (aim boxes + editor boxes): one
    # committed-value record and one typing tint, shared by both.
    # The tint is purely visual - it never touches the value, the
    # selection tracking, or the undo stack.
    def _box_set_text(self, box, name, text):
        """Write text into a typeable box and record it as the
        box's committed value: a commit or a re-sync clears the
        typing tint and re-baselines it. The caller keeps the box
        enabled while writing (a disabled box refuses deletes).
        The textvariable trace (see _box_bind_typing) stays quiet
        while the write runs, so a programmatic write never
        tints the box it just re-synced."""
        self._box_writing.add(name)
        try:
            box.delete(0, "end")
            box.insert(0, text)
        except tk.TclError:
            return
        finally:
            self._box_writing.discard(name)
        self._box_committed[name] = text
        try:
            box.config(bg="#16213c", fg=COLORS["text"],
                       insertbackground="#dbe7ff")
        except tk.TclError:
            pass

    def _box_bind_typing(self, box, name):
        """Watch a typeable box for typing: every key release
        re-checks it against its committed value. A textvariable
        trace does the same check on every text change - typing,
        paste, a spinbox arrow - so the tint never depends on one
        key event arriving: the editor boxes are Spinboxes, and
        their KeyRelease can be swallowed on the live path while
        the text still changes (the tint stayed dark in the
        editor while the angle/power Entry boxes tinted). The
        trace calls the same _box_key_typed check, and the
        KeyRelease binding stays as a backstop. The baseline is
        seeded here from the text the box already shows, so the
        first keystroke tints instead of silently recording."""
        box.bind("<KeyRelease>",
                 lambda _e, b=box, n=name: self._box_key_typed(b, n))
        try:
            var = tk.StringVar(value=box.get())
        except tk.TclError:
            return
        box.config(textvariable=var)
        var.trace_add(
            "write",
            lambda *_a, b=box, n=name: self._box_key_typed(b, n))
        self._box_vars[name] = var
        self._box_committed[name] = box.get()

    def _box_key_typed(self, box, name):
        """A key was released in a typeable box: tint it white
        while its text differs from the committed value (an
        uncommitted edit), clear the tint when it matches again.
        A box with no baseline yet records the current text
        instead of tinting - it was just created or rebuilt.
        The same check runs from the textvariable trace, so it
        also stays quiet during a programmatic write."""
        if name in self._box_writing:
            return
        try:
            cur = box.get()
        except tk.TclError:
            return
        if name not in self._box_committed:
            self._box_committed[name] = cur
            return
        if cur != self._box_committed[name]:
            # White box, dark text - and a dark caret: the pale
            # caret is invisible on white.
            box.config(bg="#ffffff", fg="#16213c",
                       insertbackground="#16213c")
        else:
            box.config(bg="#16213c", fg=COLORS["text"],
                       insertbackground="#dbe7ff")

    def _ed_box_stale(self, name, key):
        """True when the named editor box was last synced for a
        different target than `key` (or was never synced): the
        value sitting in the box belongs to another selection -
        a paste picks a new item without a redraw, so the boxes
        still show the old selection's values - and committing it
        would silently resize the new item and push undo steps
        for a change nobody made. The caller resets the box to
        the current target instead. A typed value is unaffected:
        typing never changes the selection, so the key still
        matches and the value commits as before."""
        return self._ed_box_synced.get(name) != key

    def _ed_box_untouched(self, box, name):
        """True when the box still shows its committed text: the
        user has not typed into it since the last sync. Commit
        runs before every canvas press and Save, and with
        several items selected an untouched box must be a
        no-op - it shows the primary's value, and applying that
        to the rest of the selection would silently overwrite
        their differing values (and push an undo step) for a
        change nobody made. Typing, or a spinbox arrow, changes
        the text away from the committed baseline, and only
        then does a commit apply to every selected item."""
        try:
            return box.get() == self._box_committed.get(name)
        except tk.TclError:
            return True

    def _ed_collect_prop_targets(self, kind):
        """(keys, dicts) for every selected item that has the
        orbit / path / pulse property `kind`, in selection order
        (the primary first, so a box shows its value when it has
        the property, else the first selected item that does). A
        selected wormhole contributes each mouth that has it.
        The keys name the applicable selections, for the
        stale-box guard."""
        keys = []
        out = []
        for skind, idx, item in self._ed_selections():
            if skind == "wormhole":
                if isinstance(item, dict):
                    for mouth in ("a", "b"):
                        mv = item.get(mouth)
                        if isinstance(mv, dict) and kind in mv:
                            keys.append((skind, idx, mouth))
                            out.append(mv)
            elif isinstance(item, dict) and kind in item:
                keys.append((skind, idx))
                out.append(item)
        return keys, out

    def _ed_motion_targets(self, kind):
        """(stale_key, [dicts]) the Orbit / Path speed box edits.
        With several items selected: every selected item that
        has that motion. With at most one selected: the
        motion-armed object, exactly as before - the Orbit and
        Path tools arm an object without selecting it, and the
        box has always edited that one."""
        ed = self.editor
        if ed is None:
            return None, []
        sel = ed.get("sel") or []
        if len(sel) > 1:
            keys, out = self._ed_collect_prop_targets(kind)
            if out:
                return (kind, tuple(keys)), out
            return (kind, tuple(sel)), []
        tgt = self._ed_motion_target(kind)
        return (kind, ed.get("motion_sel")), \
            ([tgt] if tgt is not None else [])

    def _ed_speed_changed(self, kind, box, fmt, clamp):
        """Commit a speed box to every target at once (one undo
        step for the whole multi-apply), writing the clamped
        value back even when it already matches: typing 9.9 over
        a 1.50 orbit must not leave "9.9" in the box."""
        key, targets = self._ed_motion_targets(kind)
        if not targets:
            return
        if self._ed_box_stale(kind, key):
            self._ed_sync_speed_boxes()
            return
        if self._ed_box_untouched(box, kind):
            return
        try:
            v = float(box.get())
        except Exception:
            v = None
        if v is None or not math.isfinite(v):
            # not a number, or inf/nan: put the real value back
            # right away instead of leaving the bad text until
            # focus leaves (same pattern as the Size box)
            self._box_set_text(box, kind,
                               fmt % targets[0][kind]["speed"])
            return
        new = clamp(v)
        if any(t[kind]["speed"] != new for t in targets):
            self.ed_push_undo()
            for t in targets:
                t[kind]["speed"] = new
        self.ed_dirty = True
        self._box_set_text(box, kind, fmt % new)

    def _ed_orbit_spd_changed(self, arrow=False):
        # The spinbox arrows step through zero instead of
        # bouncing off it: the box already shows the stepped
        # value (0.00 from either side), so the step direction
        # is which side of the current speed it landed on, and
        # the clamp snaps a near-zero landing to the far side.
        # Typed commits (Enter / FocusOut / press / Save) pass
        # arrow=False and keep the plain +0.05 snap.
        direction = 0
        if arrow:
            _key, targets = self._ed_motion_targets("orbit")
            try:
                stepped = float(self.ed_orbit_spd.get())
            except Exception:
                stepped = None
            if targets and stepped is not None \
                    and math.isfinite(stepped):
                direction = -1 if stepped < \
                    targets[0]["orbit"]["speed"] else 1
        self._ed_speed_changed(
            "orbit", self.ed_orbit_spd, "%.2f",
            lambda v: _clamp_orbit_speed(v, direction))

    def _ed_path_spd_changed(self):
        self._ed_speed_changed("path", self.ed_path_spd,
                               "%.1f", _clamp_path_speed)

    def _ed_commit_speed_boxes(self):
        """Write both speed boxes and the pulse box into the editor
        dict. A typed value only reaches the dict on Enter /
        focus-out, so Save and Playtest commit first - otherwise a
        typed speed would be silently dropped. A box whose value
        belongs to another selection is NOT committed: each
        *_changed handler checks the box against the target it was
        last synced for and resets it instead (see
        _ed_box_stale) - a paste picks a new selection without a
        redraw, and committing the old selection's box values
        would silently resize the new item."""
        self._ed_orbit_spd_changed()
        self._ed_path_spd_changed()
        self._ed_pulse_changed()
        self._ed_size_changed()
        self._ed_mass_changed()

    def _ed_sync_speed_boxes(self):
        """Show the selected motion's speeds in the boxes (called on
        every editor redraw). A box with no target is greyed out
        and blank; a box the user is typing in is left alone -
        but only while it still belongs to the current targets: a
        click that changed the selection makes the recorded key
        stale, and the box is re-synced to the new targets even
        though it still has focus (clicking the canvas never moves
        focus out of a box, so a plain focus check would leave
        the old selection's text sitting there forever). With
        several items selected the box shows the first selected
        item that has the motion (the primary when it does) and
        committing applies to all of them."""
        ed = self.editor
        for kind, box in (("orbit", self.ed_orbit_spd),
                          ("path", self.ed_path_spd)):
            key, targets = self._ed_motion_targets(kind) \
                if ed is not None else (None, [])
            if not targets:
                if self.root.focus_get() is box \
                        and self._ed_box_synced.get(kind) == key:
                    box.config(state="disabled")
                    continue
                box.config(state="normal")
                self._box_set_text(box, kind, "")
                box.config(state="disabled")
                self._ed_box_synced[kind] = key
                continue
            box.config(state="normal")
            if self.root.focus_get() is box \
                    and self._ed_box_synced.get(kind) == key:
                continue   # don't fight the user's typing
            self._ed_box_synced[kind] = key
            val = targets[0][kind]["speed"]
            text = ("%.2f" % val) if kind == "orbit" \
                else ("%.1f" % val)
            try:
                cur = float(box.get())
            except Exception:
                cur = None
            if cur is None or abs(cur - val) > 1e-9:
                self._box_set_text(box, kind, text)
            else:
                self._box_committed[kind] = text

    def _ed_pulse_target(self):
        """The pulsed object the Pulse box edits: the selected
        object when it has a pulse, else the motion-selected one
        (the same fallback the speed boxes use). A wormhole
        selection carries no mouth, so it takes the motion-selected
        mouth first, else any pulsed mouth. Returns the dict
        holding the pulse, or None."""
        ed = self.editor
        if ed is None:
            return None
        sel = self._ed_primary_sel()
        if sel is not None:
            kind, idx = sel
            if kind == "planet":
                if isinstance(idx, int) and idx < len(ed["planets"]):
                    p = ed["planets"][idx]
                    if "pulse" in p:
                        return p
            elif kind in ("start", "target"):
                lst = ed["starts"] if kind == "start" else ed["targets"]
                if isinstance(idx, int) and 0 <= idx < len(lst):
                    if "pulse" in lst[idx]:
                        return lst[idx]
            elif kind == "core":
                if isinstance(idx, int) and idx < len(ed["cores"]):
                    c = ed["cores"][idx]
                    if isinstance(c, dict) and "pulse" in c:
                        return c
            elif kind == "fuel":
                if isinstance(idx, int) and idx < len(ed["fuel"]):
                    f = ed["fuel"][idx]
                    if isinstance(f, dict) and "pulse" in f:
                        return f
            elif kind == "barrier":
                if isinstance(idx, int) and idx < len(ed["barriers"]):
                    b = ed["barriers"][idx]
                    if isinstance(b, dict) and "pulse" in b:
                        return b
            elif kind == "wormhole":
                if isinstance(idx, int) and idx < len(ed["wormholes"]):
                    w = ed["wormholes"][idx]
                    if isinstance(w, dict):
                        ms = ed.get("motion_sel")
                        if ms is not None and ms[0] == "wormhole" \
                                and isinstance(ms[1], tuple) \
                                and len(ms[1]) == 2 \
                                and ms[1][0] == idx:
                            mv = w.get(ms[1][1])
                            if isinstance(mv, dict) and "pulse" in mv:
                                return mv
                        for mouth in ("a", "b"):
                            mv = w.get(mouth)
                            if isinstance(mv, dict) and "pulse" in mv:
                                return mv
        return self._ed_motion_target("pulse")

    def _ed_pulse_targets(self):
        """(stale_key, [dicts]) the Pulse box edits. With several
        items selected: every selected item that has a pulse
        (each pulsed wormhole mouth included). With at most one
        selected: the old single target - the selected object
        when it has a pulse, else the motion-armed one."""
        ed = self.editor
        if ed is None:
            return None, []
        sel = ed.get("sel") or []
        if len(sel) > 1:
            keys, out = self._ed_collect_prop_targets("pulse")
            if out:
                return tuple(keys), out
            return tuple(sel), []
        tgt = self._ed_pulse_target()
        key = (tuple(sel), ed.get("motion_sel"))
        return key, ([tgt] if tgt is not None else [])

    def _ed_pulse_changed(self):
        key, targets = self._ed_pulse_targets()
        if not targets:
            return
        if self._ed_box_stale("pulse", key):
            self._ed_sync_pulse_box()
            return
        if self._ed_box_untouched(self.ed_pulse, "pulse"):
            return
        try:
            v = float(self.ed_pulse.get())
        except Exception:
            v = None
        if v is None or not math.isfinite(v):
            self._box_set_text(self.ed_pulse, "pulse",
                               "%g" % targets[0]["pulse"]["period"])
            return
        new = round(max(1.0, min(30.0, v)), 1)
        if any(t["pulse"]["period"] != new for t in targets):
            # one undo step for the whole multi-apply; each item
            # keeps its own on-time/phase, clamped to the cycle
            self.ed_push_undo()
            for t in targets:
                pu = t["pulse"]
                pu["period"] = new
                if pu["on"] > new:
                    pu["on"] = new   # on-time never exceeds cycle
        self.ed_dirty = True
        # always write the clamped value back (see orbit above)
        self._box_set_text(self.ed_pulse, "pulse", "%g" % new)

    def _ed_sync_pulse_box(self):
        """Show the selected pulse's period in the box (called on
        every editor redraw, like the speed boxes - so it survives
        UI rebuilds). No pulsed object: greyed out and blank; a
        box the user is typing in is left alone, unless its
        recorded key went stale (selection changed - see
        _ed_sync_speed_boxes). With several items selected the
        box shows the first selected item that has a pulse and
        committing applies to all of them."""
        key, targets = self._ed_pulse_targets()
        if not targets:
            self.ed_pulse.config(state="normal")
            if self.root.focus_get() is not self.ed_pulse \
                    or self._ed_box_synced.get("pulse") != key:
                self._box_set_text(self.ed_pulse, "pulse", "")
            self.ed_pulse.config(state="disabled")
            self._ed_box_synced["pulse"] = key
            return
        self.ed_pulse.config(state="normal")
        if self.root.focus_get() is self.ed_pulse \
                and self._ed_box_synced.get("pulse") == key:
            return   # don't fight the user's typing
        self._ed_box_synced["pulse"] = key
        val = targets[0]["pulse"]["period"]
        try:
            cur = float(self.ed_pulse.get())
        except Exception:
            cur = None
        if cur is None or abs(cur - val) > 1e-9:
            self._box_set_text(self.ed_pulse, "pulse", "%g" % val)
        else:
            self._box_committed["pulse"] = "%g" % val

    def _ed_size_target_for(self, kind, idx):
        """The Size target tuple (kind, idx, lo, hi, default) for
        one selected item, or None when it has no size (a
        barrier) or the selection is stale."""
        ed = self.editor
        if ed is None or not isinstance(idx, int):
            return None
        if kind == "start" and 0 <= idx < len(ed["starts"]):
            return ("start", idx, PAD_R_MIN, PAD_R_MAX, PAD_RADIUS)
        if kind == "target" and 0 <= idx < len(ed["targets"]):
            return ("target", idx, DOCK_R_MIN, DOCK_R_MAX,
                    DOCK_RADIUS)
        if kind == "core" and 0 <= idx < len(ed["cores"]):
            return ("core", idx, CORE_R_MIN, CORE_R_MAX,
                    CORE_RADIUS)
        if kind == "fuel" and 0 <= idx < len(ed["fuel"]):
            return ("fuel", idx, FUEL_R_MIN, FUEL_R_MAX,
                    FUEL_RADIUS)
        if kind == "wormhole" and 0 <= idx < len(ed["wormholes"]):
            return ("wormhole", idx, WORMHOLE_R_MIN, WORMHOLE_R_MAX,
                    WORMHOLE_RADIUS)
        if kind == "planet" and 0 <= idx < len(ed["planets"]):
            return ("planet", idx, PLANET_R_MIN, PLANET_R_MAX,
                    planet_true_r(ed["planets"][idx]))
        return None

    def _ed_size_targets(self):
        """Every selected object the Size box edits, in selection
        order: pads, docks, cores, fuel canisters, wormholes and
        planets (barriers have no size). The first one - the
        primary when it has a size - is what the box shows."""
        out = []
        for kind, idx, _item in self._ed_selections():
            tgt = self._ed_size_target_for(kind, idx)
            if tgt is not None:
                out.append(tgt)
        return out

    def _ed_size_target(self):
        """The first selected object the Size box edits, or None."""
        targets = self._ed_size_targets()
        return targets[0] if targets else None

    def _ed_size_get(self, tgt):
        """The current radius of the Size target."""
        kind, idx, _lo, _hi, default = tgt
        ed = self.editor
        if kind == "start":
            return pad_r(ed["starts"][idx])
        if kind == "target":
            return dock_r(ed["targets"][idx])
        if kind == "core":
            return core_r(ed["cores"][idx])
        if kind == "fuel":
            return fuel_r(ed["fuel"][idx])
        if kind == "planet":
            return planet_true_r(ed["planets"][idx])
        return wormhole_r(ed["wormholes"][idx])

    def _ed_size_set(self, tgt, new):
        """Write a radius into the Size target. The resize helpers
        take a delta, so the delta is (new - current); they clamp
        to the kind bounds and drop "r" when it returns to the
        default."""
        kind, idx, lo, hi, default = tgt
        ed = self.editor
        if kind == "start":
            mv = ed["starts"][idx]
            self._ed_resize_mover(mv, new - pad_r(mv), lo, hi, default)
        elif kind == "target":
            mv = ed["targets"][idx]
            self._ed_resize_mover(mv, new - dock_r(mv), lo, hi, default)
        elif kind == "core":
            self._ed_resize_pickup(ed["cores"], idx,
                                   new - core_r(ed["cores"][idx]),
                                   lo, hi, default)
        elif kind == "fuel":
            self._ed_resize_pickup(ed["fuel"], idx,
                                   new - fuel_r(ed["fuel"][idx]),
                                   lo, hi, default)
        elif kind == "planet":
            self._ed_resize_planet(
                ed, idx, new - planet_true_r(ed["planets"][idx]))
        else:
            self._ed_resize_wormhole(ed, idx,
                                     new - wormhole_r(
                                         ed["wormholes"][idx]))

    def _ed_size_changed(self):
        targets = self._ed_size_targets()
        if not targets:
            return
        key = tuple((t[0], t[1]) for t in targets)
        if self._ed_box_stale("size", key):
            self._ed_sync_size_box()
            return
        if self._ed_box_untouched(self.ed_size, "size"):
            return
        tgt = targets[0]
        try:
            v = float(self.ed_size.get())
        except Exception:
            v = None
        if v is None or not math.isfinite(v):
            # not a number, or inf/nan: they parse as floats but are
            # not radii, so reject them like any bad text - and put
            # the real value back right away instead of leaving the
            # bad text until focus leaves
            self.ed_size.config(state="normal")
            self._box_set_text(self.ed_size, "size",
                               "%g" % self._ed_size_get(tgt))
            return
        # the box shows "%g" of the true radius, so a value nobody
        # touched parses back to the displayed figure, not the exact
        # float (a shaped planet's true radius is the bounding radius
        # of its 2-decimal offsets, e.g. 30.01666 shown as 30.0167).
        # Only resize an item when its clamped value differs from
        # what its radius displays as - otherwise every
        # save/playtest would "correct" it and re-round its
        # vertices. Each kind clamps to its own bounds.
        plan = []
        for t in targets:
            new = _clamp_r(v, t[2], t[3], t[4])
            shown = float("%g" % self._ed_size_get(t))
            if new != shown:
                plan.append((t, new))
        if not plan:
            # no resize, but the box still has to show the clamped
            # value: typing 100 over a planet already at r=100
            # must not leave "100" (or "1000") sitting there
            new = _clamp_r(v, tgt[2], tgt[3], tgt[4])
            self._box_set_text(self.ed_size, "size", "%g" % new)
            return
        self.ed_push_undo()   # one step for the whole multi-apply
        for t, new in plan:
            self._ed_size_set(t, new)
        self.ed_dirty = True
        # write back the true radius, not the typed one: a shaped
        # planet's bounding radius re-rounds a hair off the typed
        # value (99.9973 for a typed 100), and the box must show
        # what the planet really is
        self._box_set_text(self.ed_size, "size",
                           "%g" % self._ed_size_get(tgt))

    def _ed_sync_size_box(self):
        """Show the selected object's radius in the Size box
        (called on every editor redraw, like the speed boxes).
        No size target: greyed out and blank; a box the user is
        typing in is left alone, unless its recorded key went
        stale (selection changed - see _ed_sync_speed_boxes).
        With several items selected the box shows the first
        selected item that has a size and committing applies to
        all of them, each clamped to its own kind bounds."""
        targets = self._ed_size_targets()
        if not targets:
            self.ed_size.config(state="normal")
            if self.root.focus_get() is not self.ed_size \
                    or self._ed_box_synced.get("size") is not None:
                self._box_set_text(self.ed_size, "size", "")
            self.ed_size.config(state="disabled")
            self._ed_box_synced["size"] = None
            return
        tgt = targets[0]
        key = tuple((t[0], t[1]) for t in targets)
        self.ed_size.config(state="normal")
        if self.root.focus_get() is self.ed_size \
                and self._ed_box_synced.get("size") == key:
            return   # don't fight the user's typing
        self._ed_box_synced["size"] = key
        val = self._ed_size_get(tgt)
        try:
            cur = float(self.ed_size.get())
        except Exception:
            cur = None
        if cur is None or abs(cur - val) > 1e-9:
            self._box_set_text(self.ed_size, "size", "%g" % val)
        else:
            self._box_committed["size"] = "%g" % val

    def _ed_mass_targets(self):
        """The indices of every selected planet, in selection
        order: only a planet (round or shaped) has a mass. The
        first one - the primary when it is a planet - is what
        the box shows."""
        ed = self.editor
        if ed is None:
            return []
        return [idx for kind, idx, _item in self._ed_selections()
                if kind == "planet" and isinstance(idx, int)
                and 0 <= idx < len(ed["planets"])]

    def _ed_mass_target(self):
        """The first selected planet the Mass box edits, or None."""
        targets = self._ed_mass_targets()
        return targets[0] if targets else None

    def _ed_mass_get(self, idx):
        """The selected planet's current mass multiplier."""
        return planet_mass(self.editor["planets"][idx])

    def _ed_mass_changed(self):
        """Commit the Mass box to every selected planet at once
        (one undo step): clamp out-of-range values into
        0.1..10.0 and store the setting, or reset the box to
        the current value on unparseable/non-finite input (same
        pattern as the Size box - inf/nan are rejected, not
        silently defaulted). Back to 1.0 drops the "mass" key,
        so the planet reads as a normal one."""
        targets = self._ed_mass_targets()
        if not targets:
            return
        key = tuple(("planet", i) for i in targets)
        if self._ed_box_stale("mass", key):
            self._ed_sync_mass_box()
            return
        if self._ed_box_untouched(self.ed_mass, "mass"):
            return
        idx = targets[0]
        try:
            v = float(self.ed_mass.get())
        except Exception:
            v = None
        if v is None or not math.isfinite(v):
            self._box_set_text(self.ed_mass, "mass",
                               "%.2f" % self._ed_mass_get(idx))
            return
        new = round(_clamp_r(v, MASS_MIN, MASS_MAX, MASS_DEFAULT), 2)
        if all(new == float("%.2f" % self._ed_mass_get(i))
               for i in targets):
            # no change, but the box still has to show the clamped
            # value: typing 11 over a planet already at mass 10.0
            # must not leave "11" in the box
            self._box_set_text(self.ed_mass, "mass", "%.2f" % new)
            return
        self.ed_push_undo()   # one step for the whole multi-apply
        for i in targets:
            if new == MASS_DEFAULT:
                self.editor["planets"][i].pop("mass", None)
            else:
                self.editor["planets"][i]["mass"] = new
        self.ed_dirty = True
        self._box_set_text(self.ed_mass, "mass", "%.2f" % new)

    def _ed_sync_mass_box(self):
        """Show the selected planet's mass in the Mass box
        (called on every editor redraw, like the Size box).
        Enabled whenever at least one planet is in the
        selection, showing the first selected planet's mass;
        no planet selected: greyed out and blank. A box the
        user is typing in is left alone, unless its recorded
        key went stale (selection changed - see
        _ed_sync_speed_boxes)."""
        targets = self._ed_mass_targets()
        if not targets:
            self.ed_mass.config(state="normal")
            if self.root.focus_get() is not self.ed_mass \
                    or self._ed_box_synced.get("mass") is not None:
                self._box_set_text(self.ed_mass, "mass", "")
            self.ed_mass.config(state="disabled")
            self._ed_box_synced["mass"] = None
            return
        idx = targets[0]
        key = tuple(("planet", i) for i in targets)
        self.ed_mass.config(state="normal")
        if self.root.focus_get() is self.ed_mass \
                and self._ed_box_synced.get("mass") == key:
            return   # don't fight the user's typing
        self._ed_box_synced["mass"] = key
        val = self._ed_mass_get(idx)
        try:
            cur = float(self.ed_mass.get())
        except Exception:
            cur = None
        if cur is None or abs(cur - val) > 1e-9:
            self._box_set_text(self.ed_mass, "mass", "%.2f" % val)
        else:
            self._box_committed["mass"] = "%.2f" % val

    def _rotate_deg(self):
        """The Rotate tool's angle in degrees: the saved setting,
        clamped to 1..180 (old saves without the key get 15)."""
        try:
            v = int(float(self.save["settings"].get("rotate_deg", 15)))
        except (TypeError, ValueError):
            v = 15
        return max(1, min(180, v))

    def _ed_rotate_deg_changed(self):
        """Commit the Rotate deg box: clamp out-of-range values into
        1..180 and store the setting, or reset the box to the
        current value on unparseable/non-finite input (same pattern
        as the Size box - inf/nan are rejected, not silently
        defaulted)."""
        try:
            v = float(self.ed_rotate_deg.get())
        except Exception:
            v = None
        cur = self._rotate_deg()
        if v is None or not math.isfinite(v):
            self._box_set_text(self.ed_rotate_deg, "deg", "%g" % cur)
            return
        new = int(max(1, min(180, v)))
        if new != cur:
            self.save["settings"]["rotate_deg"] = new
            self.store_save()
        self._box_set_text(self.ed_rotate_deg, "deg", "%g" % new)

    def _ed_sync_rotate_deg_box(self):
        """Show the saved Rotate deg in its box (called on every
        editor redraw, like the other boxes). A box the user is
        typing in is left alone - the value is committed on
        Enter, focus-out, or the next canvas click (see ed_press),
        which is what stops a typed value sitting there after
        the user moves on."""
        cur = self._rotate_deg()
        if self.root.focus_get() is self.ed_rotate_deg:
            return   # don't fight the user's typing
        try:
            shown = float(self.ed_rotate_deg.get())
        except Exception:
            shown = None
        if shown is None or shown != cur:
            self._box_set_text(self.ed_rotate_deg, "deg", "%g" % cur)
        else:
            self._box_committed["deg"] = "%g" % cur

    def _ed_par_changed(self):
        """Commit the Par box: clamp into 1..20 and write the
        clamped value back, or reset to the committed value on
        bad text (same pattern as the other editor boxes). A par
        raised above the Burns box re-clamps that box's display
        right away too - burns never go below par, and the box
        must not sit stale until Save fixes it."""
        try:
            v = float(self.ed_par.get())
        except Exception:
            v = None
        if v is None or not math.isfinite(v):
            try:
                v = float(self._box_committed.get("par", "2"))
            except Exception:
                v = 2
            if not math.isfinite(v):
                v = 2
        new = int(max(1, min(20, v)))
        self._box_set_text(self.ed_par, "par", str(new))
        try:
            burns = int(float(self.ed_burns.get()))
        except Exception:
            burns = None
        if burns is not None and burns < new:
            self._box_set_text(self.ed_burns, "burns", str(new))

    def _ed_burns_changed(self):
        """Commit the Burns box: clamp into par..20 (burns never
        go below par) and write the clamped value back."""
        try:
            v = float(self.ed_burns.get())
        except Exception:
            v = None
        try:
            par = int(float(self.ed_par.get()))
        except Exception:
            par = 1
        par = max(1, min(20, par))
        if v is None or not math.isfinite(v):
            # reset to the committed value, re-clamped against
            # par: par may have risen since it was committed
            try:
                v = float(self._box_committed.get("burns", "4"))
            except Exception:
                v = 4
            if not math.isfinite(v):
                v = 4
        new = int(max(par, min(20, v)))
        self._box_set_text(self.ed_burns, "burns", str(new))

    def _ed_time_changed(self):
        """Commit the Time box: clamp into 10..120 seconds and
        write the clamped value back, or reset to the committed
        value on bad text."""
        try:
            v = float(self.ed_time.get())
        except Exception:
            v = None
        if v is None or not math.isfinite(v):
            self._box_set_text(self.ed_time, "time",
                               self._box_committed.get("time", "25"))
            return
        new = max(10.0, min(120.0, v))
        self._box_set_text(self.ed_time, "time", "%g" % new)

    def _ed_probes_changed(self):
        """Commit the Probes box: clamp into 1..(pads) and write
        the clamped value back - typing 5 with 4 pads (or 1 pad)
        shows 4 (or 1) after the commit, never the typed 5. A
        probes count lowered below the Probe par box re-clamps
        that box's display right away too, like Par/Burns."""
        hi = 1
        docks = 1
        if self.editor is not None:
            hi = max(1, min(STARTS_MAX, len(self.editor["starts"])))
            docks = max(1, min(DOCKS_MAX,
                               len(self.editor["targets"])))
        try:
            v = float(self.ed_probes.get())
        except Exception:
            v = None
        if v is None or not math.isfinite(v):
            try:
                v = float(self._box_committed.get("probes", "1"))
            except Exception:
                v = 1
            if not math.isfinite(v):
                v = 1
        new = int(max(1, min(hi, v)))
        self._box_set_text(self.ed_probes, "probes", str(new))
        try:
            probe_par = int(float(self.ed_probe_par.get()))
        except Exception:
            probe_par = None
        if probe_par is not None and probe_par > min(docks, new):
            self._box_set_text(self.ed_probe_par, "probe_par",
                               str(min(docks, new)))

    def _ed_probe_par_changed(self):
        """Commit the Probe par box: clamp into 1..(docks, probes)
        and write the clamped value back."""
        hi = 1
        if self.editor is not None:
            try:
                probes = int(float(self.ed_probes.get()))
            except Exception:
                probes = 1
            hi = max(1, min(DOCKS_MAX, len(self.editor["targets"]),
                            probes))
        try:
            v = float(self.ed_probe_par.get())
        except Exception:
            v = None
        if v is None or not math.isfinite(v):
            # reset to the committed value, re-clamped: probes
            # or docks may have shrunk since it was committed
            try:
                v = float(self._box_committed.get("probe_par", "1"))
            except Exception:
                v = 1
            if not math.isfinite(v):
                v = 1
        new = int(max(1, min(hi, v)))
        self._box_set_text(self.ed_probe_par, "probe_par", str(new))

    def _ed_commit_level_boxes(self):
        """Commit the level-level editor boxes (Par, Burns, Time,
        Probes, Probe par) - the same job _ed_commit_speed_boxes
        does for the selection boxes. Save and Playtest commit
        first, so a typed value is never silently dropped; a
        canvas click commits too (see ed_press), so a typed value
        never sits in the box after the user moves on. Order
        matters: Burns clamps against Par, Probe par against
        Probes."""
        if self.editor is None:
            return
        self._ed_par_changed()
        self._ed_burns_changed()
        self._ed_time_changed()
        self._ed_probes_changed()
        self._ed_probe_par_changed()

    def _ed_commit_all_boxes(self, include_deg=True):
        """Commit every editor box: the selection boxes and the
        level boxes, and (unless include_deg is False) the Deg
        setting. Runs before a canvas click changes the selection
        (see ed_press), before Save / Playtest read the boxes, and
        before a tool switch, Exit, or a scale rebuild drops the
        selection or the boxes themselves (those controls are
        takefocus=0, so no FocusOut fires first) - so a typed
        value is capped and written back instead of sitting in
        the box after the user moves on. A paste never
        runs this: it picks a new selection without a click, and
        committing the old selection's box values to it would
        resize the pasted item - the stale-key check guards that
        path. _editor_level passes include_deg=False: Deg is a
        global setting, not level data, and _editor_level never
        commits it (F26 4a) - the Deg handler commits it only on
        real input (Enter / FocusOut / a canvas click / a tool
        switch / Exit / a rebuild). The wheel
        never runs this either (F28): a wheel turn only re-syncs
        the boxes, dropping an uncommitted typed value."""
        self._ed_commit_speed_boxes()
        self._ed_commit_level_boxes()
        if include_deg:
            self._ed_rotate_deg_changed()

    # ---------------------------------------------------------------
    # Editor undo / redo (Ctrl+Z / Ctrl+Y): snapshots of the editor
    # dict's content keys. A press or wheel turn that changes nothing
    # pushes nothing, so undo never replays a no-op click; a planet
    # drag pushes once at drag start, not once per drag event.
    # ---------------------------------------------------------------
    _ED_CONTENT_KEYS = ("planets", "starts", "targets", "cores", "fuel",
                        "wormholes", "barriers", "core_order")

    def _ed_snapshot(self):
        ed = self.editor
        return copy.deepcopy({k: ed[k] for k in self._ED_CONTENT_KEYS})

    def _ed_restore(self, snap):
        ed = self.editor
        for k, v in snap.items():
            ed[k] = copy.deepcopy(v)
        # transient UI state never survives an undo: the selection
        # may point at a planet the undone change removed
        ed["sel"] = []
        ed["motion_sel"] = None
        ed["drag"] = None
        ed["marquee"] = None
        ed["marquee_add"] = False
        ed["_marquee_prev_sel"] = None
        ed["_marquee_prev_motion"] = None
        for key in ("worm_next", "orbit_next", "path_next",
                    "_drag_before", "drag_x", "drag_y",
                    "drag_mouth",
                    "orbit_mover", "path_mover", "orbit_barrier",
                    "path_barrier", "orbit_core", "path_core",
                    "orbit_fuel", "path_fuel",
                    "orbit_wormhole", "path_wormhole", "shape_poly"):
            ed[key] = None
        # the box keys go too: they record which selection each box
        # was last synced for, and the selection is None now - so
        # every recorded key is stale. Leaving them would let a
        # stale box value recommit on reselect: type a size, undo,
        # reselect the same planet, Save, and the undone size comes
        # back. A reset makes the next commit see the box as stale
        # and re-sync it to the current value instead.
        self._ed_box_synced = {}
        self.ed_dirty = True

    def ed_push_undo(self):
        """Push the current editor content for one Ctrl+Z step, and
        clear the redo stack: a new change forks the history."""
        if self.editor is None:
            return
        self._ed_undo.append(self._ed_snapshot())
        if len(self._ed_undo) > 50:
            self._ed_undo.pop(0)
        self._ed_redo.clear()

    def _ed_push_if_changed(self, before):
        """Push the pre-change snapshot when the editor content
        actually changed during a press or wheel turn."""
        if self.editor is None:
            return
        if self._ed_snapshot() != before:
            self._ed_undo.append(before)
            if len(self._ed_undo) > 50:
                self._ed_undo.pop(0)
            self._ed_redo.clear()

    def _ed_flush_drag_undo(self):
        """Settle a finished (or interrupted) drag's undo step:
        push the snapshot taken at drag start, but only when the
        drag actually changed the content. Called on release,
        and before a new press or a tool switch drops the drag,
        so a real drag change is never merged into the next
        action's undo step."""
        ed = self.editor
        if ed is None:
            return
        before = ed.get("_drag_before")
        if before is not None:
            ed["_drag_before"] = None
            self._ed_push_if_changed(before)

    def _ed_remap_after_delete(self, deleted):
        """Remap every index-bearing piece of editor state after
        items were deleted: `deleted` maps kind -> the set of
        pre-delete indices removed. Selection, motion target,
        pending Orbit/Path arms, the drag, and the pre-marquee
        snapshot all shift down past the deletions; anything
        pointing at a deleted item is dropped. Without this an
        armed Orbit/Path target silently lands on whichever item
        slid into its index."""
        ed = self.editor
        if ed is None:
            return

        def remap(kind, idx):
            gone = deleted.get(kind)
            if not gone or not isinstance(idx, int):
                return idx
            if idx in gone:
                return None
            return idx - sum(1 for d in gone if d < idx)

        def remap_sel(sel):
            out = []
            for kind, idx in sel or []:
                ni = remap(kind, idx)
                if ni is not None:
                    out.append((kind, ni))
            return out

        def remap_motion(ms):
            if not ms or len(ms) != 2:
                return ms
            kind, ref = ms
            if kind == "mover":
                mk, mi = ref
                ni = remap(mk, mi)
                return ("mover", (mk, ni)) if ni is not None else None
            if kind == "wormhole":
                ni = remap("wormhole", ref[0])
                return ("wormhole", (ni, ref[1])) \
                    if ni is not None else None
            ni = remap(kind, ref)
            return (kind, ni) if ni is not None else None

        ed["sel"] = remap_sel(ed.get("sel"))
        if ed.get("_marquee_prev_sel") is not None:
            ed["_marquee_prev_sel"] = remap_sel(
                ed["_marquee_prev_sel"])
        ed["motion_sel"] = remap_motion(ed.get("motion_sel"))
        ed["_marquee_prev_motion"] = remap_motion(
            ed.get("_marquee_prev_motion"))
        for key, kind in (("orbit_next", "planet"),
                          ("path_next", "planet"),
                          ("orbit_barrier", "barrier"),
                          ("path_barrier", "barrier"),
                          ("orbit_core", "core"),
                          ("path_core", "core"),
                          ("orbit_fuel", "fuel"),
                          ("path_fuel", "fuel")):
            if ed.get(key) is not None:
                ed[key] = remap(kind, ed[key])
        for key in ("orbit_mover", "path_mover"):
            arm = ed.get(key)
            if arm is not None:
                ni = remap(arm[0], arm[1])
                ed[key] = (arm[0], ni) if ni is not None else None
        for key in ("orbit_wormhole", "path_wormhole"):
            arm = ed.get(key)
            if arm is not None:
                ni = remap("wormhole", arm[0])
                ed[key] = (ni, arm[1]) if ni is not None else None
        drag = ed.get("drag")
        if drag is not None:
            ni = remap(drag[0], drag[1])
            if ni is None:
                ed["drag"] = None
                ed["drag_x"] = None
                ed["drag_y"] = None
                ed["drag_mouth"] = None
            else:
                ed["drag"] = (drag[0], ni)

    def _ed_arm(self, which):
        """The pending Orbit/Path arm as (kind, index), or None.
        `which` is "orbit" or "path"."""
        ed = self.editor
        if ed is None:
            return None
        for key, kind in ((which + "_next", "planet"),
                          (which + "_barrier", "barrier"),
                          (which + "_core", "core"),
                          (which + "_fuel", "fuel")):
            if ed.get(key) is not None:
                return (kind, ed[key])
        arm = ed.get(which + "_mover")
        if arm is not None:
            return (arm[0], arm[1])
        arm = ed.get(which + "_wormhole")
        if arm is not None:
            return ("wormhole", arm[0])
        return None

    def _ed_clear_arm(self, which, remove_partial=False):
        """Drop a pending Orbit/Path arm. For a path, the
        half-drawn route goes too when it is not a real path yet
        (fewer than 2 points), or unconditionally with
        remove_partial (Escape cancels the whole drawing)."""
        ed = self.editor
        if ed is None:
            return
        if which == "path":
            arm = self._ed_arm("path")
            if arm is not None:
                kind, idx = arm
                lists = {"planet": ed["planets"],
                         "start": ed["starts"],
                         "target": ed["targets"],
                         "core": ed["cores"],
                         "fuel": ed["fuel"],
                         "barrier": ed["barriers"]}
                item = None
                if kind == "wormhole":
                    mouth = ed["path_wormhole"][1]
                    if idx < len(ed["wormholes"]) and isinstance(
                            ed["wormholes"][idx], dict):
                        item = ed["wormholes"][idx].get(mouth)
                elif idx < len(lists[kind]):
                    item = lists[kind][idx]
                if isinstance(item, dict) and "path" in item and (
                        remove_partial
                        or len(item["path"]["pts"]) < 2):
                    del item["path"]
        for suffix in ("_next", "_mover", "_barrier", "_core",
                       "_fuel", "_wormhole"):
            ed[which + suffix] = None

    def _ed_drop_stale_arm(self, which):
        """An Orbit/Path arm goes stale when the selection has
        since moved to a different item (a double-click rename
        detour, a paste): the next Orbit/Path click then starts
        fresh instead of completing the old arm at that point.
        An empty selection does not stale it - deleting another
        item clears the selection and remaps the arm, and the
        arm must still land on its item."""
        ed = self.editor
        if ed is None:
            return
        arm = self._ed_arm(which)
        sel = ed.get("sel") or []
        if arm is not None and sel and arm not in sel:
            self._ed_clear_arm(which)

    def _ed_cancel_pending_shapes(self):
        """Cancel half-drawn shape/barrier/wormhole/marquee work
        (a double-click rename detour): the drag settles its
        undo step first, so a real move is never merged into
        the rename's step or lost."""
        ed = self.editor
        if ed is None:
            return
        self._ed_flush_drag_undo()
        ed["drag"] = None
        ed["drag_x"] = None
        ed["drag_y"] = None
        ed["drag_mouth"] = None
        ed["marquee"] = None
        ed["marquee_add"] = False
        ed["_marquee_prev_sel"] = None
        ed["_marquee_prev_motion"] = None
        ed["shape_poly"] = None
        ed["barrier_poly"] = None
        ed["barrier_rect"] = None
        ed["barrier_cur"] = None
        ed["delbarrier_poly"] = None
        ed["delbarrier_rect"] = None
        ed["delbarrier_cur"] = None
        ed["worm_next"] = None
        self.ed_dirty = True

    def _ed_escape(self):
        """Escape cancels whatever is half-done in the editor -
        an in-progress marquee (restoring the selection it
        replaced), a half-drawn shape/barrier, a half-placed
        wormhole mouth, a pending Orbit/Path arm - and nothing
        else: with nothing pending it is a no-op, and it never
        clears a settled selection."""
        if self.mode != "editor" or self.editor is None:
            return
        ed = self.editor
        if ed.get("marquee") is not None:
            ed["marquee"] = None
            ed["marquee_add"] = False
            if ed.get("_marquee_prev_sel") is not None:
                ed["sel"] = ed["_marquee_prev_sel"]
                ed["motion_sel"] = ed.get("_marquee_prev_motion")
            ed["_marquee_prev_sel"] = None
            ed["_marquee_prev_motion"] = None
            self.ed_dirty = True
            return
        if ed.get("shape_poly") or ed.get("barrier_poly") \
                or ed.get("barrier_rect") is not None \
                or ed.get("delbarrier_poly") \
                or ed.get("delbarrier_rect") is not None \
                or ed.get("worm_next") is not None:
            self._ed_cancel_pending_shapes()
            return
        if self._ed_arm("orbit") is not None:
            self._ed_clear_arm("orbit")
            self.ed_dirty = True
        if self._ed_arm("path") is not None:
            self._ed_clear_arm("path", remove_partial=True)
            self.ed_dirty = True

    def ed_undo(self):
        if self.mode != "editor" or self.editor is None:
            return
        # Ctrl+Z mid-drag undoes the drag itself: settle its
        # undo step first, or the undo would jump past the drag
        # and take the prior edit with it.
        self._ed_flush_drag_undo()
        if not self._ed_undo:
            self.message = "Nothing to undo."
            return
        self._ed_redo.append(self._ed_snapshot())
        self._ed_restore(self._ed_undo.pop())
        self.message = "Undone."

    def ed_redo(self):
        if self.mode != "editor" or self.editor is None:
            return
        # Same mid-drag settle as undo: a real drag change forks
        # the history, so there is nothing left to redo.
        self._ed_flush_drag_undo()
        if not self._ed_redo:
            self.message = "Nothing to redo."
            return
        self._ed_undo.append(self._ed_snapshot())
        self._ed_restore(self._ed_redo.pop())
        self.message = "Redone."

    @staticmethod
    def _ed_rotate_mover(mv, deg):
        """Rotate a mover's motion by deg degrees (positive =
        clockwise on screen): an orbit's phase advances by the
        angle, so the item rides along its orbit; a path's
        waypoints rotate around the path centroid. The stored x/y
        is re-synced to the new t=0 position, so deleting the
        motion later leaves the item where the rotation put it.
        The phase is wrapped to [-pi, pi] so it survives a share
        code round-trip (codes clamp phases to [-7, 7])."""
        if "path" in mv:
            pth = mv["path"]
            cx, cy = barrier_centroid(pth["pts"])
            pth["pts"] = rotate_poly(pth["pts"], cx, cy, deg)
        elif "orbit" in mv:
            orb = mv["orbit"]
            orb["phase"] = round(
                (orb["phase"] + math.radians(deg) + math.pi)
                % (2.0 * math.pi) - math.pi, 4)
        else:
            return
        nx, ny = mover_at(mv, 0.0)
        mv["x"], mv["y"] = round(nx, 1), round(ny, 1)

    def _ed_rotate_wormhole(self, ed, wi, deg):
        """Rotate a wormhole pair by deg around the pair's midpoint:
        each mouth's motion turns with it - an orbit's center turns
        around the midpoint and its phase advances, a path's
        waypoints turn around the midpoint - so the pair stays
        coherent at every mission time."""
        w = ed["wormholes"][wi]
        ax, ay, bx, by = _wormhole_base(w)
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        if not isinstance(w, dict):
            nax, nay = rotate_poly([[ax, ay]], mx, my, deg)[0]
            nbx, nby = rotate_poly([[bx, by]], mx, my, deg)[0]
            ed["wormholes"][wi] = [round(nax), round(nay),
                                   round(nbx), round(nby)]
            return ed["wormholes"][wi]
        for key in ("a", "b"):
            mv = w[key]
            if "path" in mv:
                pth = mv["path"]
                pth["pts"] = rotate_poly(pth["pts"], mx, my, deg)
                nx, ny = mover_at(mv, 0.0)
                mv["x"], mv["y"] = round(nx, 1), round(ny, 1)
            elif "orbit" in mv:
                orb = mv["orbit"]
                ncx, ncy = rotate_poly([[orb["cx"], orb["cy"]]],
                                       mx, my, deg)[0]
                orb["cx"], orb["cy"] = round(ncx, 1), round(ncy, 1)
                orb["phase"] = round(
                    (orb["phase"] + math.radians(deg) + math.pi)
                    % (2.0 * math.pi) - math.pi, 4)
                nx, ny = mover_at(mv, 0.0)
                mv["x"], mv["y"] = round(nx, 1), round(ny, 1)
            else:
                nx, ny = rotate_poly([[mv["x"], mv["y"]]],
                                     mx, my, deg)[0]
                mv["x"], mv["y"] = round(nx, 1), round(ny, 1)
        return w

    @staticmethod
    def _ed_clamp_translation(pts):
        """The one translation that brings every point of `pts`
        inside the 960x600 field, (0, 0) when they already fit,
        or None when the span is wider or taller than the field
        and no shift can fit it. The rotate paths use it the way
        the drag paths use _ed_clamp_item_to_field: the whole
        item shifts as one, never collapsing at the edge."""
        xs = [q[0] for q in pts]
        ys = [q[1] for q in pts]
        if max(xs) - min(xs) > WIDTH or max(ys) - min(ys) > HEIGHT:
            return None
        dx = 0
        if min(xs) < 0:
            dx = -min(xs)
        elif max(xs) > WIDTH:
            dx = WIDTH - max(xs)
        dy = 0
        if min(ys) < 0:
            dy = -min(ys)
        elif max(ys) > HEIGHT:
            dy = HEIGHT - max(ys)
        return (dx, dy)

    def _ed_rotate_at(self, gx, gy, deg):
        """Rotate a core/fuel icon around its own center without
        changing its position or orbit/path. Other rotatable objects
        keep their existing shape or route behavior."""
        ed = self.editor
        hint = None
        for key, lst, get_r in (("core", ed["cores"], core_r),
                                ("fuel", ed["fuel"], fuel_r)):
            for i, entry in enumerate(lst):
                ex, ey = _pickup_pos(entry, 0.0)
                if math.hypot(gx - ex, gy - ey) > max(14, get_r(entry)):
                    continue
                angle = round((_pickup_rotation(entry) + deg) % 360.0, 2)
                if angle >= 360.0:
                    angle = 0.0
                if isinstance(entry, dict):
                    entry["rotation"] = angle
                else:
                    lst[i] = {"x": ex, "y": ey, "rotation": angle}
                ed["sel"] = [(key, i)]
                ed["motion_sel"] = (key, i)
                self.ed_dirty = True
                return True
        for i, pl in enumerate(ed["planets"]):
            if "shape" not in pl:
                continue
            pts = shape_abs_points(pl["x"], pl["y"], pl["shape"])
            if point_in_polygon(gx, gy, pts):
                # the rotated shape is clamped back into the
                # field as one item (centre, orbit and path shift
                # with it), like a drag; a shape whose span no
                # longer fits is refused instead
                new_shape = rotate_poly(pl["shape"], 0, 0, deg)
                shift = self._ed_clamp_translation(
                    shape_abs_points(pl["x"], pl["y"], new_shape))
                if shift is None:
                    self.message = ("That rotation wouldn't fit "
                                    "in the field.")
                    self.ed_dirty = True
                    return True
                pl["shape"] = new_shape
                if shift != (0, 0):
                    self._ed_shift_item("planet", pl, *shift)
                ed["sel"] = [("planet", i)]
                ed["motion_sel"] = ("planet", i)
                self.ed_dirty = True
                return True
        for bi, poly in enumerate(ed["barriers"]):
            pts = poly["poly"] if isinstance(poly, dict) else poly
            if point_in_polygon(gx, gy, pts):
                cx, cy = barrier_centroid(pts)
                new_pts = rotate_poly(pts, cx, cy, deg)
                shift = self._ed_clamp_translation(new_pts)
                if shift is None:
                    self.message = ("That rotation wouldn't fit "
                                    "in the field.")
                    self.ed_dirty = True
                    return True
                if isinstance(poly, dict):
                    poly["poly"] = new_pts
                    entry = poly
                else:
                    ed["barriers"][bi] = new_pts
                    entry = new_pts
                if shift != (0, 0):
                    self._ed_shift_item("barrier", entry, *shift)
                ed["sel"] = [("barrier", bi)]
                ed["motion_sel"] = ("barrier", bi)
                self.ed_dirty = True
                return True
        for wi, w in enumerate(ed["wormholes"]):
            ax, ay, bx, by = _wormhole_base(w)
            wr = max(20, wormhole_r(w) + 3)
            if math.hypot(gx - ax, gy - ay) <= wr or \
                    math.hypot(gx - bx, gy - by) <= wr:
                # rotate a copy, clamp the pair into the field as
                # one item, and only then commit it - a pair whose
                # span no longer fits keeps its old rotation
                w2 = copy.deepcopy(w)
                # the plain-list branch replaces the entry rather
                # than mutating it, so take the return value - the
                # throwaway dict's entry is the rotated pair
                w2 = self._ed_rotate_wormhole(
                    {"wormholes": [w2]}, 0, deg)
                if not self._ed_clamp_item_to_field("wormhole", w2):
                    self.message = ("That rotation wouldn't fit "
                                    "in the field.")
                    self.ed_dirty = True
                    return True
                ed["wormholes"][wi] = w2
                ed["sel"] = [("wormhole", wi)]
                ed["motion_sel"] = ("wormhole", (wi, "a"))
                self.ed_dirty = True
                return True
        for key, lst in (("start", ed["starts"]),
                         ("target", ed["targets"])):
            for i, mv in enumerate(lst):
                mx, my = mover_xy(mv)
                rad = max(16, pad_r(mv) + 4) if key == "start" \
                    else dock_r(mv) + 4
                if math.hypot(gx - mx, gy - my) > rad:
                    continue
                if "orbit" in mv or "path" in mv:
                    # a rotated path is clamped back into the
                    # field as one item; an orbit only advances
                    # its phase, and orbits may swing off the
                    # field by design, so it is left alone
                    mv2 = copy.deepcopy(mv)
                    self._ed_rotate_mover(mv2, deg)
                    if "path" in mv2 and not \
                            self._ed_clamp_item_to_field(key, mv2):
                        self.message = ("That rotation wouldn't fit "
                                        "in the field.")
                        self.ed_dirty = True
                        return True
                    lst[i] = mv2
                    ed["sel"] = [(key, i)]
                    ed["motion_sel"] = ("mover", (key, i))
                    self.ed_dirty = True
                    return True
                hint = "still"
        for i, pl in enumerate(ed["planets"]):
            if "shape" in pl:
                continue
            if math.hypot(gx - pl["x"], gy - pl["y"]) > pl["r"]:
                continue
            if "orbit" in pl or "path" in pl:
                pl2 = copy.deepcopy(pl)
                self._ed_rotate_mover(pl2, deg)
                if "path" in pl2 and not \
                        self._ed_clamp_item_to_field("planet", pl2):
                    self.message = ("That rotation wouldn't fit "
                                    "in the field.")
                    self.ed_dirty = True
                    return True
                ed["planets"][i] = pl2
                ed["sel"] = [("planet", i)]
                ed["motion_sel"] = ("planet", i)
                self.ed_dirty = True
                return True
            hint = "planet"
        if hint == "planet":
            self.message = "Only shaped planets and barriers rotate."
        elif hint == "still":
            self.message = "That item has nothing to rotate."
        else:
            return False
        self.ed_dirty = True
        return True

    def ed_press(self, gx, gy, shift=False):
        """One editor click: snapshot first, run the tool, and push
        the snapshot when the content actually changed. The boxes
        are committed first, while the selection is still the old
        one: a typed value caps onto its target (mass 11 becomes
        10.0) instead of sitting in the box after the click moves
        on. The speed and pulse boxes are synced to the (possibly
        new) target right away: a click can arm an orbit, add a
        pulse, or change the selection, and a Save before the next
        redraw would otherwise commit the boxes' stale creation
        defaults (a fresh pulse reads as 1 s). The sync respects
        a box the user is typing in - unless its recorded key
        went stale, which is exactly a selection change."""
        if self.editor is None:
            return
        self._ed_flush_drag_undo()
        self._ed_commit_all_boxes()
        before = self._ed_snapshot()
        self._ed_press_inner(gx, gy, shift)
        self._ed_push_if_changed(before)
        self._ed_sync_speed_boxes()
        self._ed_sync_pulse_box()
        self._ed_sync_size_box()
        self._ed_sync_mass_box()
        self._ed_sync_rotate_deg_box()

    def _ed_press_inner(self, gx, gy, shift=False):
        ed = self.editor
        if ed is None:
            return
        tool = self.ed_tool.get()
        gx = max(10.0, min(WIDTH - 10.0, gx))
        gy = max(10.0, min(HEIGHT - 10.0, gy))
        if tool == "select":
            # Select: click an object to select it (and drag it),
            # Shift+click toggles it in and out of the selection,
            # press on empty canvas and drag to box-select. Pads,
            # docks, cores, fuel, wormholes and barriers can be
            # selected, not just planets - and selected objects can
            # be deleted with the Delete key.
            hit = self._ed_hit_test(gx, gy)
            if hit is not None:
                kind, idx, mouth = hit
                if shift:
                    # Shift+click toggles the item in/out of the
                    # selection and never starts a drag
                    if (kind, idx) in ed["sel"]:
                        ed["sel"] = [s for s in ed["sel"]
                                     if s != (kind, idx)]
                        # the motion target follows the item, not
                        # the clicked mouth: toggling a wormhole
                        # off by its other mouth must still drop
                        # the stale target, or the speed boxes keep
                        # editing a deselected wormhole
                        if self._ed_motion_sel_item(
                                ed.get("motion_sel")) == (kind, idx):
                            prim = self._ed_primary_sel()
                            ed["motion_sel"] = (
                                self._ed_motion_sel_for(*prim)
                                if prim is not None else None)
                    else:
                        ed["sel"] = ed["sel"] + [(kind, idx)]
                        ed["motion_sel"] = self._ed_motion_sel_for(
                            kind, idx, mouth)
                    ed["drag"] = None
                    self.ed_dirty = True
                    return
                # plain press on an item: pressing one already
                # selected keeps the whole selection (so a drag
                # moves all of it); pressing a new one replaces it
                if (kind, idx) not in ed["sel"]:
                    ed["sel"] = [(kind, idx)]
                ed["motion_sel"] = self._ed_motion_sel_for(
                    kind, idx, mouth)
                ed["drag"] = (kind, idx)
                if kind == "wormhole":
                    # Sel-drag moves ONLY the grabbed mouth: the
                    # other mouth stays exactly where it is, with
                    # its own orbit/path untouched. The anchor is
                    # the press point; each drag event shifts by
                    # the pointer's move since the last one, so
                    # the mouth never jumps under the cursor.
                    ed["drag_mouth"] = mouth
                ed["drag_x"] = round(max(30.0, min(WIDTH - 30.0, gx)))
                ed["drag_y"] = round(max(30.0, min(HEIGHT - 30.0, gy)))
                self.ed_dirty = True
                return
            # empty canvas: start a marquee - the box is drawn
            # while dragging and the selection is settled on
            # release (a press-release with almost no movement is
            # a click, not a box). Shift+drag adds to the
            # selection instead of replacing it.
            ed["marquee"] = [round(gx), round(gy), round(gx), round(gy)]
            ed["marquee_add"] = bool(shift)
            ed["_marquee_prev_sel"] = list(ed["sel"])
            ed["_marquee_prev_motion"] = ed.get("motion_sel")
            if not shift:
                # a plain press on empty canvas drops the old
                # selection at once, as a click always did - the
                # box then builds the new one from scratch, while
                # Shift+drag keeps the old selection to add to
                ed["sel"] = []
                ed["motion_sel"] = None
            ed["drag"] = None
            self.ed_dirty = True
            return
        if tool == "rotate":
            # rotate whatever is under the click: the Rotate deg box
            # sets the angle, Shift reverses; a still core/fuel
            # swings around the field center, while a still pad,
            # dock or round planet has no orientation, so it is a
            # no-op with a hint
            deg = -float(self._rotate_deg()) if shift \
                else float(self._rotate_deg())
            self._ed_rotate_at(gx, gy, deg)
            return
        if tool == "planet":
            for i, p in enumerate(ed["planets"]):
                if math.hypot(gx - p["x"], gy - p["y"]) <= p["r"] + 4:
                    if shift:
                        # Shift+click toggles a repulsor (pushes
                        # instead of pulls) on the clicked planet.
                        if p.get("repel"):
                            del p["repel"]
                        else:
                            p["repel"] = True
                        ed["sel"] = [("planet", i)]
                        ed["motion_sel"] = ("planet", i)
                        self.ed_dirty = True
                        return
                    ed["drag"] = ("planet", i)
                    ed["sel"] = [("planet", i)]
                    ed["motion_sel"] = ("planet", i)
                    ed["drag_x"] = round(
                        max(30.0, min(WIDTH - 30.0, gx)))
                    ed["drag_y"] = round(
                        max(30.0, min(HEIGHT - 30.0, gy)))
                    self.ed_dirty = True
                    return
            n = len(ed["planets"])
            if n >= 24:
                self.message = "At most 24 planets."
            else:
                cand = {"x": round(gx), "y": round(gy), "r": 26}
                covered = self._ed_planet_covers_pad_dock(ed, cand)
                if covered is not None:
                    # the mirror of the pad/dock tools refusing a
                    # planet's crash radius: a planet placed over
                    # a pad or dock breaks the level the same way
                    self.message = (f"A planet can't cover a "
                                    f"{covered}.")
                else:
                    ed["planets"].append(
                        {"x": cand["x"], "y": cand["y"], "r": 26,
                         "color": PLANET_COLORS[
                             n % len(PLANET_COLORS)],
                         "label": self._ed_free_planet_label(ed, "P")})
                    ed["sel"] = [("planet", n)]
                    ed["motion_sel"] = ("planet", n)
        elif tool in ("start", "target"):
            # clicking an existing pad/dock with its own tool
            # selects it and arms a drag (the Planet tool's spirit)
            # instead of stacking an exact duplicate on it
            lst = ed["starts"] if tool == "start" else ed["targets"]
            for i, mv in enumerate(lst):
                mx, my = mover_xy(mv)
                rad = pad_r(mv) + 4 if tool == "start" \
                    else dock_r(mv) + 4
                if math.hypot(gx - mx, gy - my) <= rad:
                    ed["drag"] = (tool, i)
                    ed["sel"] = [(tool, i)]
                    ed["motion_sel"] = ("mover", (tool, i))
                    ed["drag_x"] = round(
                        max(30.0, min(WIDTH - 30.0, gx)))
                    ed["drag_y"] = round(
                        max(30.0, min(HEIGHT - 30.0, gy)))
                    self.ed_dirty = True
                    return
            cap = STARTS_MAX if tool == "start" else DOCKS_MAX
            what = "start pads" if tool == "start" else "docks"
            if len(lst) >= cap:
                self.message = f"At most {cap} {what}."
            elif self._ed_on_wormhole_mouth(ed, gx, gy):
                # the mirror of the Wormhole tool refusing a mouth
                # on a pad/dock: a pad inside the warp radius
                # would warp the ship away at launch
                one = "start pad" if tool == "start" else "dock"
                self.message = (f"A {one} can't sit on a "
                                f"wormhole mouth.")
            elif not point_in_barriers(gx, gy, barriers_at(ed["barriers"],
                                                           0.0)) \
                    and not _ed_on_planet(ed, gx, gy):
                lst.append({"x": round(gx), "y": round(gy)})
                ed["sel"] = [(tool, len(lst) - 1)]
                ed["motion_sel"] = ("mover", (tool, len(lst) - 1))
        elif tool == "core":
            # clicking an existing core selects it and arms a
            # drag (the Planet tool's spirit) instead of stacking
            # an exact duplicate on it - the Fuel tool deletes on
            # a re-click, but a core re-click destroying the core
            # would be a surprise, so it selects
            for i, entry in enumerate(ed["cores"]):
                ex, ey = _pickup_pos(entry, 0.0)
                if math.hypot(gx - ex, gy - ey) \
                        <= max(14, core_r(entry)):
                    ed["drag"] = ("core", i)
                    ed["sel"] = [("core", i)]
                    ed["motion_sel"] = ("core", i)
                    ed["drag_x"] = round(
                        max(30.0, min(WIDTH - 30.0, gx)))
                    ed["drag_y"] = round(
                        max(30.0, min(HEIGHT - 30.0, gy)))
                    self.ed_dirty = True
                    return
            if len(ed["cores"]) >= 24:
                self.message = "At most 24 cores."
            else:
                need = _wormhole_pickup_need(gx, gy, ed["wormholes"],
                                             CORE_RADIUS)
                if need is not None:
                    # a core that close to a mouth is uncollectable -
                    # the warp swallows the ship before it can reach
                    # the core. The gap must exceed wormhole_r +
                    # core_r + 5 px (41 px at the default sizes).
                    # The check is against the mouths' current
                    # position; a moving mouth may still sweep past
                    # it later.
                    self.message = ("Too close to a wormhole mouth - "
                                    f"cores need {need:.0f} px of room.")
                else:
                    ed["cores"].append([round(gx), round(gy)])
                    ed["sel"] = [("core", len(ed["cores"]) - 1)]
                    ed["motion_sel"] = ("core", len(ed["cores"]) - 1)
        elif tool == "fuel":
            for i, fu in enumerate(ed["fuel"]):
                fx, fy = _pickup_pos(fu, 0.0)
                if math.hypot(gx - fx, gy - fy) <= 14:
                    del ed["fuel"][i]
                    self._ed_remap_after_delete({"fuel": {i}})
                    self.ed_dirty = True
                    return
            if len(ed["fuel"]) < FUEL_MAX:
                need = _wormhole_pickup_need(gx, gy, ed["wormholes"],
                                             FUEL_RADIUS)
                if need is not None:
                    # a canister that close to a mouth is
                    # uncollectable - the warp swallows the ship
                    # before it can reach the fuel, the same rule
                    # the Core tool enforces.
                    self.message = ("Too close to a wormhole mouth - "
                                    f"fuel needs {need:.0f} px of room.")
                else:
                    ed["fuel"].append([round(gx), round(gy)])
                    ed["sel"] = [("fuel", len(ed["fuel"]) - 1)]
                    ed["motion_sel"] = ("fuel", len(ed["fuel"]) - 1)
        elif tool == "shape":
            if ed["shape_poly"] is None:
                ed["shape_poly"] = []
            poly = ed["shape_poly"]
            if len(poly) >= 3 and math.hypot(
                    gx - poly[0][0], gy - poly[0][1]) <= 12:
                # clicked the first corner again: close the shape
                self._ed_finish_shape()
                return
            if len(poly) >= SHAPE_MAX_PTS:
                # refuse the extra corner at draw time: saving
                # truncates a shape to SHAPE_MAX_PTS points, which
                # would mangle a shape drawn past the cap
                self.message = (f"A shaped planet can have at most "
                                f"{SHAPE_MAX_PTS} points - click the "
                                f"first point to finish it.")
                self.ed_dirty = True
                return
            poly.append([round(gx), round(gy)])
        elif tool == "wormhole":
            # at the cap no pair can be created, so the cap flow
            # below (first mouth pends, second is refused and the
            # pending mouth drops) takes precedence over the
            # mouth-spot validation
            refusal = self._ed_mouth_refusal(ed, gx, gy) \
                if len(ed["wormholes"]) < 8 else None
            if refusal is not None:
                # a mouth in a core/fuel gap or on a pad/dock is
                # refused like the mirrored placements; a pending
                # first mouth stays pending so the second mouth
                # can still be placed somewhere legal
                self.message = refusal
            elif ed["worm_next"] is None:
                ed["worm_next"] = [round(gx), round(gy)]
            elif [round(gx), round(gy)] == ed["worm_next"]:
                # both mouths at the same point is a degenerate
                # pair (the warp would go nowhere): refuse the
                # click and keep the first mouth pending
                self.message = ("The two wormhole mouths can't be "
                                "at the same point.")
            elif len(ed["wormholes"]) < 8:
                ed["wormholes"].append(ed["worm_next"] + [round(gx),
                                                          round(gy)])
                ed["worm_next"] = None
                ed["sel"] = [("wormhole", len(ed["wormholes"]) - 1)]
                ed["motion_sel"] = ("wormhole",
                                    (len(ed["wormholes"]) - 1, "b"))
            else:
                # at the cap: the second mouth is refused, so the
                # half-placed first mouth is dropped too - leaving
                # it pending left the tool stuck, refusing every
                # further click with no way to cancel it
                ed["worm_next"] = None
        elif tool == "orbit":
            self._ed_drop_stale_arm("orbit")
            if ed["orbit_next"] is not None \
                    and ed["orbit_next"] >= len(ed["planets"]):
                ed["orbit_next"] = None   # the planet it pointed at is gone
            if ed["orbit_next"] is not None:
                i = ed["orbit_next"]
                p = ed["planets"][i]
                if math.hypot(gx - p["x"], gy - p["y"]) <= p["r"] + 4:
                    ed["orbit_next"] = None      # clicked it again: cancel
                    ed["sel"] = [("planet", i)]
                    ed["motion_sel"] = ("planet", i)
                else:
                    p["orbit"] = self._ed_orbit_spec(
                        p["x"], p["y"], gx, gy)
                    p.pop("path", None)   # one motion type per planet
                    ed["orbit_next"] = None
                    ed["sel"] = [("planet", i)]
                    ed["motion_sel"] = ("planet", i)
            elif ed["orbit_mover"] is not None:
                # a pad/dock is armed: click its center point, or
                # click it again to cancel
                mkey, mi = ed["orbit_mover"]
                mv = ed["starts" if mkey == "start"
                       else "targets"][mi]
                mx, my = mover_xy(mv)
                rad = 16 if mkey == "start" else DOCK_RADIUS + 4
                ed["sel"] = [(mkey, mi)]
                if math.hypot(gx - mx, gy - my) <= rad:
                    ed["orbit_mover"] = None      # clicked it: cancel
                    ed["motion_sel"] = ("mover", (mkey, mi))
                else:
                    mv["orbit"] = self._ed_orbit_spec(mx, my, gx, gy)
                    mv.pop("path", None)   # one motion type each
                    ed["motion_sel"] = ("mover", ed["orbit_mover"])
                    ed["orbit_mover"] = None
            elif ed.get("orbit_barrier") is not None:
                # a barrier is armed: click its orbit center, or
                # click the barrier again to cancel
                i = ed["orbit_barrier"]
                if i >= len(ed["barriers"]):
                    ed["orbit_barrier"] = None   # the wall is gone
                else:
                    b = ed["barriers"][i]
                    poly = _barrier_poly(b)
                    cx, cy = barrier_centroid(poly)
                    ed["sel"] = [("barrier", i)]
                    if point_in_polygon(gx, gy, poly):
                        ed["orbit_barrier"] = None  # clicked it: cancel
                        ed["motion_sel"] = ("barrier", i)
                    else:
                        if not isinstance(b, dict):
                            b = {"poly": [list(q) for q in poly]}
                            ed["barriers"][i] = b
                        b["orbit"] = self._ed_orbit_spec(
                            cx, cy, gx, gy)
                        b.pop("path", None)   # one motion type each
                        ed["orbit_barrier"] = None
                        ed["motion_sel"] = ("barrier", i)
            elif ed.get("orbit_core") is not None:
                # a core is armed: click its orbit center, or click
                # the core again to cancel
                i = ed["orbit_core"]
                if i >= len(ed["cores"]):
                    ed["orbit_core"] = None   # the core is gone
                else:
                    cx, cy = _pickup_pos(ed["cores"][i], 0.0)
                    ed["sel"] = [("core", i)]
                    if math.hypot(gx - cx, gy - cy) <= 14:
                        ed["orbit_core"] = None  # clicked it: cancel
                        ed["motion_sel"] = ("core", i)
                    else:
                        if not isinstance(ed["cores"][i], dict):
                            ed["cores"][i] = {"x": round(cx),
                                              "y": round(cy)}
                        c = ed["cores"][i]
                        c["orbit"] = self._ed_orbit_spec(
                            cx, cy, gx, gy)
                        c.pop("path", None)   # one motion type each
                        ed["orbit_core"] = None
                        ed["motion_sel"] = ("core", i)
            elif ed.get("orbit_fuel") is not None:
                # a fuel canister is armed: click its orbit center,
                # or click the canister again to cancel
                i = ed["orbit_fuel"]
                if i >= len(ed["fuel"]):
                    ed["orbit_fuel"] = None   # the canister is gone
                else:
                    fx, fy = _pickup_pos(ed["fuel"][i], 0.0)
                    ed["sel"] = [("fuel", i)]
                    if math.hypot(gx - fx, gy - fy) <= 14:
                        ed["orbit_fuel"] = None  # clicked it: cancel
                        ed["motion_sel"] = ("fuel", i)
                    else:
                        if not isinstance(ed["fuel"][i], dict):
                            ed["fuel"][i] = {"x": round(fx),
                                             "y": round(fy)}
                        f = ed["fuel"][i]
                        f["orbit"] = self._ed_orbit_spec(
                            fx, fy, gx, gy)
                        f.pop("path", None)   # one motion type each
                        ed["orbit_fuel"] = None
                        ed["motion_sel"] = ("fuel", i)
            elif ed.get("orbit_wormhole") is not None:
                # a wormhole mouth is armed: click its orbit center, or
                # click the mouth again to cancel - the other mouth is
                # untouched, so one mouth can orbit while the other
                # sits still
                i, mouth = ed["orbit_wormhole"]
                if i >= len(ed["wormholes"]):
                    ed["orbit_wormhole"] = None   # the pair is gone
                else:
                    ax, ay, bx, by = _wormhole_base(ed["wormholes"][i])
                    mx, my = (ax, ay) if mouth == "a" else (bx, by)
                    ed["sel"] = [("wormhole", i)]
                    ed["motion_sel"] = ("wormhole", (i, mouth))
                    if math.hypot(gx - mx, gy - my) <= 20:
                        ed["orbit_wormhole"] = None  # clicked it: cancel
                    else:
                        # validate BEFORE converting a plain pair
                        # to a dict: a refused orbit must leave the
                        # content byte-identical, with no undo step
                        spec = self._ed_orbit_spec(mx, my, gx, gy)
                        radius = spec["radius"]
                        if spec["cx"] - radius < 0 \
                                or spec["cx"] + radius > WIDTH \
                                or spec["cy"] - radius < 0 \
                                or spec["cy"] + radius > HEIGHT:
                            # the mouth would sweep off the field: a
                            # warp to an off-field mouth strands the
                            # probe, so refuse the orbit
                            self.message = ("That orbit would carry "
                                            "the mouth off the field.")
                            ed["orbit_wormhole"] = None
                        else:
                            w = ed["wormholes"][i]
                            if not isinstance(w, dict):
                                w = {"a": {"x": ax, "y": ay},
                                     "b": {"x": bx, "y": by}}
                                ed["wormholes"][i] = w
                            mv = w[mouth]
                            if not isinstance(mv, dict):
                                mv = {"x": mx, "y": my}
                                w[mouth] = mv
                            mv["orbit"] = spec
                            mv.pop("path", None)  # one motion type each
                            ed["orbit_wormhole"] = None
                            ed["motion_sel"] = ("wormhole", (i, mouth))
            else:
                hit = None
                for i, p in enumerate(ed["planets"]):
                    if math.hypot(gx - p["x"], gy - p["y"]) <= p["r"] + 4:
                        hit = ("planet", i)
                        break
                if hit is None:
                    for key, lst, rad in (("start", ed["starts"], 16),
                                          ("target", ed["targets"],
                                           DOCK_RADIUS + 4)):
                        for mi, mv in enumerate(lst):
                            mx, my = mover_xy(mv)
                            if math.hypot(gx - mx, gy - my) <= rad:
                                hit = ("mover", (key, mi))
                                break
                        if hit is not None:
                            break
                if hit is None:
                    for i, b in enumerate(ed["barriers"]):
                        if point_in_polygon(gx, gy, _barrier_poly(b)):
                            hit = ("barrier", i)
                            break
                if hit is None:
                    for i, c in enumerate(ed["cores"]):
                        cx, cy = _pickup_pos(c, 0.0)
                        if math.hypot(gx - cx, gy - cy) <= 14:
                            hit = ("core", i)
                            break
                if hit is None:
                    for i, f in enumerate(ed["fuel"]):
                        fx, fy = _pickup_pos(f, 0.0)
                        if math.hypot(gx - fx, gy - fy) <= 14:
                            hit = ("fuel", i)
                            break
                if hit is None:
                    for i, w in enumerate(ed["wormholes"]):
                        ax, ay, bx, by = _wormhole_base(w)
                        mouth = None
                        if math.hypot(gx - ax, gy - ay) <= 20:
                            mouth = "a"
                        elif math.hypot(gx - bx, gy - by) <= 20:
                            mouth = "b"
                        if mouth is not None:
                            hit = ("wormhole", (i, mouth))
                            break
                if hit is not None:
                    kind, idx = hit
                    # every Orbit click selects the clicked item
                    # and points the speed boxes at it, planet or
                    # not, arming or stopping: a stale motion
                    # target would keep editing a deselected item
                    if kind == "planet":
                        p = ed["planets"][idx]
                        ed["sel"] = [("planet", idx)]
                        ed["motion_sel"] = ("planet", idx)
                        if "orbit" in p:
                            del p["orbit"]       # click again: stop it
                        else:
                            ed["orbit_next"] = idx
                    elif kind == "mover":
                        mkey, mi = idx
                        mv = ed["starts" if mkey == "start"
                                 else "targets"][mi]
                        ed["sel"] = [(mkey, mi)]
                        ed["motion_sel"] = ("mover", idx)
                        if "orbit" in mv:
                            del mv["orbit"]   # stop it
                        else:
                            ed["orbit_mover"] = idx
                    elif kind == "barrier":
                        b = ed["barriers"][idx]
                        ed["sel"] = [("barrier", idx)]
                        ed["motion_sel"] = ("barrier", idx)
                        if isinstance(b, dict) and "orbit" in b:
                            del b["orbit"]       # click again: stop it
                        else:
                            ed["orbit_barrier"] = idx
                    elif kind == "core":
                        c = ed["cores"][idx]
                        ed["sel"] = [("core", idx)]
                        ed["motion_sel"] = ("core", idx)
                        if isinstance(c, dict) and "orbit" in c:
                            del c["orbit"]       # click again: stop it
                        else:
                            ed["orbit_core"] = idx
                    elif kind == "fuel":
                        f = ed["fuel"][idx]
                        ed["sel"] = [("fuel", idx)]
                        ed["motion_sel"] = ("fuel", idx)
                        if isinstance(f, dict) and "orbit" in f:
                            del f["orbit"]       # click again: stop it
                        else:
                            ed["orbit_fuel"] = idx
                    else:
                        # a wormhole mouth: idx is (i, "a") or (i, "b")
                        i, mouth = idx
                        w = ed["wormholes"][i]
                        mv = w.get(mouth) if isinstance(w, dict) else None
                        ed["sel"] = [("wormhole", i)]
                        ed["motion_sel"] = ("wormhole", (i, mouth))
                        if isinstance(mv, dict) and "orbit" in mv:
                            del mv["orbit"]      # click again: stop it
                        else:
                            ed["orbit_wormhole"] = (i, mouth)
        elif tool == "path":
            self._ed_drop_stale_arm("path")
            hit = None
            for i, p in enumerate(ed["planets"]):
                if math.hypot(gx - p["x"], gy - p["y"]) <= p["r"] + 4:
                    hit = i
                    break
            if ed["path_next"] is not None \
                    and ed["path_next"] >= len(ed["planets"]):
                ed["path_next"] = None   # the planet it pointed at is gone
            if ed.get("path_barrier") is not None:
                i = ed["path_barrier"]
                if i >= len(ed["barriers"]):
                    ed["path_barrier"] = None   # the wall is gone
                else:
                    b = ed["barriers"][i]
                    poly = _barrier_poly(b)
                    ed["sel"] = [("barrier", i)]
                    ed["motion_sel"] = ("barrier", i)
                    if point_in_polygon(gx, gy, poly):
                        # Clicked the armed barrier again: finish. A
                        # path with fewer than 2 points is no path.
                        if isinstance(b, dict) and "path" in b \
                                and len(b["path"]["pts"]) < 2:
                            del b["path"]
                        ed["path_barrier"] = None
                        self.ed_dirty = True
                        return
                    if hit is None:
                        if not isinstance(b, dict):
                            b = {"poly": [list(q) for q in poly]}
                            ed["barriers"][i] = b
                        if "path" not in b:
                            cx, cy = barrier_centroid(poly)
                            b["path"] = {"pts": [[round(cx), round(cy)]],
                                         "speed": 60.0, "phase": 0.0}
                            b.pop("orbit", None)  # one motion type each
                        if len(b["path"]["pts"]) < 20:
                            b["path"]["pts"].append([round(gx), round(gy)])
                        self.ed_dirty = True
                        return
                    # clicked a planet: finish this one, then treat
                    # it as a fresh click on the new planet below
                    if isinstance(b, dict) and "path" in b \
                            and len(b["path"]["pts"]) < 2:
                        del b["path"]
                    ed["path_barrier"] = None
            elif ed.get("path_core") is not None:
                i = ed["path_core"]
                if i >= len(ed["cores"]):
                    ed["path_core"] = None   # the core is gone
                else:
                    cx, cy = _pickup_pos(ed["cores"][i], 0.0)
                    ed["sel"] = [("core", i)]
                    ed["motion_sel"] = ("core", i)
                    if math.hypot(gx - cx, gy - cy) <= 14:
                        # Clicked the armed core again: finish. A
                        # path with fewer than 2 points is no path.
                        c = ed["cores"][i]
                        if isinstance(c, dict) and "path" in c \
                                and len(c["path"]["pts"]) < 2:
                            del c["path"]
                        ed["path_core"] = None
                        self.ed_dirty = True
                        return
                    if hit is None:
                        if not isinstance(ed["cores"][i], dict):
                            ed["cores"][i] = {"x": round(cx),
                                              "y": round(cy)}
                        c = ed["cores"][i]
                        if "path" not in c:
                            c["path"] = {"pts": [[round(cx), round(cy)]],
                                         "speed": 60.0, "phase": 0.0}
                            c.pop("orbit", None)  # one motion type each
                        if len(c["path"]["pts"]) < 20:
                            c["path"]["pts"].append([round(gx), round(gy)])
                        self.ed_dirty = True
                        return
                    # clicked a planet: finish this one, then treat
                    # it as a fresh click on the new planet below
                    c = ed["cores"][i]
                    if isinstance(c, dict) and "path" in c \
                            and len(c["path"]["pts"]) < 2:
                        del c["path"]
                    ed["path_core"] = None
            elif ed.get("path_fuel") is not None:
                i = ed["path_fuel"]
                if i >= len(ed["fuel"]):
                    ed["path_fuel"] = None   # the canister is gone
                else:
                    fx, fy = _pickup_pos(ed["fuel"][i], 0.0)
                    ed["sel"] = [("fuel", i)]
                    ed["motion_sel"] = ("fuel", i)
                    if math.hypot(gx - fx, gy - fy) <= 14:
                        # Clicked the armed canister again: finish. A
                        # path with fewer than 2 points is no path.
                        f = ed["fuel"][i]
                        if isinstance(f, dict) and "path" in f \
                                and len(f["path"]["pts"]) < 2:
                            del f["path"]
                        ed["path_fuel"] = None
                        self.ed_dirty = True
                        return
                    if hit is None:
                        if not isinstance(ed["fuel"][i], dict):
                            ed["fuel"][i] = {"x": round(fx),
                                             "y": round(fy)}
                        f = ed["fuel"][i]
                        if "path" not in f:
                            f["path"] = {"pts": [[round(fx), round(fy)]],
                                         "speed": 60.0, "phase": 0.0}
                            f.pop("orbit", None)  # one motion type each
                        if len(f["path"]["pts"]) < 20:
                            f["path"]["pts"].append([round(gx), round(gy)])
                        self.ed_dirty = True
                        return
                    # clicked a planet: finish this one, then treat
                    # it as a fresh click on the new planet below
                    f = ed["fuel"][i]
                    if isinstance(f, dict) and "path" in f \
                            and len(f["path"]["pts"]) < 2:
                        del f["path"]
                    ed["path_fuel"] = None
            elif ed.get("path_wormhole") is not None:
                i, mouth = ed["path_wormhole"]
                if i >= len(ed["wormholes"]):
                    ed["path_wormhole"] = None   # the pair is gone
                else:
                    ax, ay, bx, by = _wormhole_base(ed["wormholes"][i])
                    mx, my = (ax, ay) if mouth == "a" else (bx, by)
                    ed["sel"] = [("wormhole", i)]
                    ed["motion_sel"] = ("wormhole", (i, mouth))
                    if math.hypot(gx - mx, gy - my) <= 20:
                        # Clicked the mouth again: finish. A path with
                        # fewer than 2 points is no path.
                        w = ed["wormholes"][i]
                        if isinstance(w, dict) \
                                and isinstance(w.get(mouth), dict) \
                                and "path" in w[mouth] \
                                and len(w[mouth]["path"]["pts"]) < 2:
                            del w[mouth]["path"]
                        ed["path_wormhole"] = None
                        self.ed_dirty = True
                        return
                    if hit is None:
                        w = ed["wormholes"][i]
                        if not isinstance(w, dict):
                            w = {"a": {"x": ax, "y": ay},
                                 "b": {"x": bx, "y": by}}
                            ed["wormholes"][i] = w
                        mv = w[mouth]
                        if not isinstance(mv, dict):
                            mv = {"x": mx, "y": my}
                            w[mouth] = mv
                        if "path" not in mv:
                            mv["path"] = {"pts": [[round(mx), round(my)]],
                                          "speed": 60.0, "phase": 0.0}
                            mv.pop("orbit", None)  # one motion type each
                        if len(mv["path"]["pts"]) < 20:
                            mv["path"]["pts"].append([round(gx), round(gy)])
                        self.ed_dirty = True
                        return
                    # clicked a planet: finish this one, then treat
                    # it as a fresh click on the new planet below
                    w = ed["wormholes"][i]
                    if isinstance(w, dict) \
                            and isinstance(w.get(mouth), dict) \
                            and "path" in w[mouth] \
                            and len(w[mouth]["path"]["pts"]) < 2:
                        del w[mouth]["path"]
                    ed["path_wormhole"] = None
            elif ed["path_next"] is not None:
                i = ed["path_next"]
                p = ed["planets"][i]
                ed["sel"] = [("planet", i)]
                ed["motion_sel"] = ("planet", i)
                if hit == i:
                    # Clicked the armed planet again: finish. A path
                    # with fewer than 2 points is no path at all.
                    if "path" in p and len(p["path"]["pts"]) < 2:
                        del p["path"]
                    ed["path_next"] = None
                    ed["sel"] = [("planet", i)]
                    self.ed_dirty = True
                    return
                if hit is None:
                    if "path" not in p:
                        p["path"] = {"pts": [[p["x"], p["y"]]],
                                     "speed": 60.0, "phase": 0.0}
                        p.pop("orbit", None)   # one motion type each
                    if len(p["path"]["pts"]) < 20:
                        p["path"]["pts"].append([round(gx), round(gy)])
                    self.ed_dirty = True
                    return
                # Clicked a different planet: finish this one, then
                # treat it as a fresh click on the new planet below.
                if "path" in p and len(p["path"]["pts"]) < 2:
                    del p["path"]
                ed["path_next"] = None
            elif ed["path_mover"] is not None:
                # a pad/dock is armed for a path: waypoints, or click
                # it again to finish
                mkey, mi = ed["path_mover"]
                mv = ed["starts" if mkey == "start"
                       else "targets"][mi]
                mx, my = mover_xy(mv)
                rad = 16 if mkey == "start" else DOCK_RADIUS + 4
                ed["sel"] = [(mkey, mi)]
                ed["motion_sel"] = ("mover", (mkey, mi))
                if math.hypot(gx - mx, gy - my) <= rad:
                    if "path" in mv and len(mv["path"]["pts"]) < 2:
                        del mv["path"]
                    ed["path_mover"] = None
                    self.ed_dirty = True
                    return
                if hit is None:
                    if "path" not in mv:
                        mv["path"] = {"pts": [[round(mx), round(my)]],
                                      "speed": 60.0, "phase": 0.0}
                        mv.pop("orbit", None)
                    if len(mv["path"]["pts"]) < 20:
                        mv["path"]["pts"].append([round(gx), round(gy)])
                    self.ed_dirty = True
                    return
                # clicked a planet: finish the mover, then treat it
                # as a fresh click on the new planet below
                ed["path_mover"] = None
            if hit is not None:
                p = ed["planets"][hit]
                ed["sel"] = [("planet", hit)]
                ed["motion_sel"] = ("planet", hit)
                if shift and "path" in p:
                    # Shift+click a pathed planet: toggle LOOP - the
                    # planet rides its route in a circle, back to the
                    # start, instead of ping-ponging along it.
                    if p["path"].get("loop"):
                        del p["path"]["loop"]
                    else:
                        p["path"]["loop"] = True
                elif "path" in p:
                    del p["path"]        # click a pathed planet: stop it
                else:
                    ed["path_next"] = hit
                self.ed_dirty = True
                return
            # no planet: arm the pad or the dock for a path
            for key, lst, rad in (("start", ed["starts"], 16),
                                  ("target", ed["targets"],
                                   DOCK_RADIUS + 4)):
                for mi, mv in enumerate(lst):
                    mx, my = mover_xy(mv)
                    if math.hypot(gx - mx, gy - my) > rad:
                        continue
                    ed["sel"] = [(key, mi)]
                    ed["motion_sel"] = ("mover", (key, mi))
                    if shift and "path" in mv:
                        if mv["path"].get("loop"):
                            del mv["path"]["loop"]
                        else:
                            mv["path"]["loop"] = True
                    elif "path" in mv:
                        del mv["path"]   # click a pathed mover: stop it
                    else:
                        ed["path_mover"] = (key, mi)
                    self.ed_dirty = True
                    return
            # no planet or mover: arm a barrier for a path
            for i, b in enumerate(ed["barriers"]):
                if point_in_polygon(gx, gy, _barrier_poly(b)):
                    ed["sel"] = [("barrier", i)]
                    ed["motion_sel"] = ("barrier", i)
                    if isinstance(b, dict) and "path" in b:
                        if shift:
                            if b["path"].get("loop"):
                                del b["path"]["loop"]
                            else:
                                b["path"]["loop"] = True
                        else:
                            del b["path"]   # click a pathed wall: stop it
                    else:
                        ed["path_barrier"] = i
                    self.ed_dirty = True
                    return
            # no planet, mover or barrier: arm a core for a path
            for i, c in enumerate(ed["cores"]):
                cx, cy = _pickup_pos(c, 0.0)
                if math.hypot(gx - cx, gy - cy) <= 14:
                    ed["sel"] = [("core", i)]
                    ed["motion_sel"] = ("core", i)
                    if isinstance(c, dict) and "path" in c:
                        if shift:
                            if c["path"].get("loop"):
                                del c["path"]["loop"]
                            else:
                                c["path"]["loop"] = True
                        else:
                            del c["path"]   # click a pathed core: stop it
                    else:
                        ed["path_core"] = i
                    self.ed_dirty = True
                    return
            # or a fuel canister
            for i, f in enumerate(ed["fuel"]):
                fx, fy = _pickup_pos(f, 0.0)
                if math.hypot(gx - fx, gy - fy) <= 14:
                    ed["sel"] = [("fuel", i)]
                    ed["motion_sel"] = ("fuel", i)
                    if isinstance(f, dict) and "path" in f:
                        if shift:
                            if f["path"].get("loop"):
                                del f["path"]["loop"]
                            else:
                                f["path"]["loop"] = True
                        else:
                            del f["path"]  # click a pathed canister: stop it
                    else:
                        ed["path_fuel"] = i
                    self.ed_dirty = True
                    return
            # or a wormhole mouth
            for i, w in enumerate(ed["wormholes"]):
                ax, ay, bx, by = _wormhole_base(w)
                mouth = None
                if math.hypot(gx - ax, gy - ay) <= 20:
                    mouth = "a"
                elif math.hypot(gx - bx, gy - by) <= 20:
                    mouth = "b"
                if mouth is None:
                    continue
                mv = w.get(mouth) if isinstance(w, dict) else None
                ed["sel"] = [("wormhole", i)]
                ed["motion_sel"] = ("wormhole", (i, mouth))
                if isinstance(mv, dict) and "path" in mv:
                    if shift:
                        if mv["path"].get("loop"):
                            del mv["path"]["loop"]
                        else:
                            mv["path"]["loop"] = True
                    else:
                        del mv["path"]  # click a pathed mouth: stop it
                else:
                    ed["path_wormhole"] = (i, mouth)
                self.ed_dirty = True
                return
        elif tool == "pulse":
            # click a planet to make its gravity blink on and off
            # (2 s on, 2 s off by default); click it again to stop it
            for i, p in enumerate(ed["planets"]):
                if math.hypot(gx - p["x"], gy - p["y"]) <= p["r"] + 4:
                    ed["sel"] = [("planet", i)]
                    ed["motion_sel"] = ("planet", i)
                    if p.get("pulse"):
                        del p["pulse"]
                    else:
                        p["pulse"] = {"period": 4.0, "on": 2.0,
                                      "phase": 0.0}
                    self.ed_dirty = True
                    return
            # pads and docks blink the same way (their movers are
            # always dicts, so the pulse just comes and goes)
            for key, lst, rad in (("start", ed["starts"], 16),
                                  ("target", ed["targets"],
                                   DOCK_RADIUS + 4)):
                for mi, mv in enumerate(lst):
                    mx, my = mover_xy(mv)
                    if math.hypot(gx - mx, gy - my) <= rad:
                        ed["sel"] = [(key, mi)]
                        ed["motion_sel"] = ("mover", (key, mi))
                        if mv.get("pulse"):
                            del mv["pulse"]
                        else:
                            mv["pulse"] = {"period": 4.0, "on": 2.0,
                                           "phase": 0.0}
                        self.ed_dirty = True
                        return
            # cores and fuel: a plain [x, y] becomes a dict when a
            # pulse is added, and goes back to plain when the pulse
            # leaves and nothing else moves it
            for key, lst in (("core", ed["cores"]),
                             ("fuel", ed["fuel"])):
                for i, entry in enumerate(lst):
                    ex, ey = _pickup_pos(entry, 0.0)
                    if math.hypot(gx - ex, gy - ey) <= 14:
                        ed["sel"] = [(key, i)]
                        ed["motion_sel"] = (key, i)
                        if isinstance(entry, dict) and entry.get("pulse"):
                            del entry["pulse"]
                            if not entry.get("orbit") \
                                    and not entry.get("path"):
                                lst[i] = [round(entry["x"]),
                                          round(entry["y"])]
                        else:
                            if not isinstance(entry, dict):
                                entry = {"x": round(ex), "y": round(ey)}
                                lst[i] = entry
                            entry["pulse"] = {"period": 4.0, "on": 2.0,
                                              "phase": 0.0}
                        self.ed_dirty = True
                        return
            # wormholes: the clicked mouth blinks, the other is
            # untouched - a plain pair becomes a per-mouth dict
            for i, w in enumerate(ed["wormholes"]):
                ax, ay, bx, by = _wormhole_base(w)
                mouth = None
                if math.hypot(gx - ax, gy - ay) <= 20:
                    mouth = "a"
                elif math.hypot(gx - bx, gy - by) <= 20:
                    mouth = "b"
                if mouth is None:
                    continue
                ed["sel"] = [("wormhole", i)]
                ed["motion_sel"] = ("wormhole", (i, mouth))
                if not isinstance(w, dict):
                    w = {"a": {"x": ax, "y": ay},
                         "b": {"x": bx, "y": by}}
                    ed["wormholes"][i] = w
                mv = w[mouth]
                if not isinstance(mv, dict):
                    mv = {"x": ax if mouth == "a" else bx,
                          "y": ay if mouth == "a" else by}
                    w[mouth] = mv
                if mv.get("pulse"):
                    del mv["pulse"]
                    # a pair with no motion and no pulse anywhere
                    # goes back to a plain 4-tuple
                    if not any(isinstance(w.get(m), dict)
                               and (w[m].get("orbit")
                                    or w[m].get("path")
                                    or w[m].get("pulse"))
                               for m in ("a", "b")):
                        ed["wormholes"][i] = [ax, ay, bx, by]
                else:
                    mv["pulse"] = {"period": 4.0, "on": 2.0,
                                   "phase": 0.0}
                self.ed_dirty = True
                return
            # barriers: a plain polygon becomes a dict when a pulse
            # is added, and goes back to plain when it leaves and
            # nothing else moves it or names it
            for i, b in enumerate(ed["barriers"]):
                if point_in_polygon(gx, gy, _barrier_poly(b)):
                    ed["sel"] = [("barrier", i)]
                    ed["motion_sel"] = ("barrier", i)
                    if isinstance(b, dict) and b.get("pulse"):
                        del b["pulse"]
                        if not b.get("orbit") and not b.get("path") \
                                and not b.get("label"):
                            ed["barriers"][i] = [list(q)
                                                 for q in b["poly"]]
                    else:
                        if not isinstance(b, dict):
                            b = {"poly": [list(q)
                                         for q in _barrier_poly(b)]}
                            ed["barriers"][i] = b
                        b["pulse"] = {"period": 4.0, "on": 2.0,
                                      "phase": 0.0}
                    self.ed_dirty = True
                    return
        elif tool == "barrier":
            if shift:
                # Shift+click lays down polygon corners, one per
                # click; releasing Shift finishes the shape (see
                # _on_shift_release). A barrier must be a real 2D
                # shape - two points is a line, and lines are not
                # allowed.
                if ed["barrier_poly"] is None:
                    ed["barrier_poly"] = []
                if len(ed["barrier_poly"]) >= BARRIER_MAX_PTS:
                    # refuse the extra corner at draw time: loading
                    # truncates a barrier to BARRIER_MAX_PTS
                    # points, which would mangle a longer polygon
                    self.message = (f"A barrier can have at most "
                                    f"{BARRIER_MAX_PTS} points - "
                                    f"release Shift to finish it.")
                    self.ed_dirty = True
                    return
                ed["barrier_poly"].append([round(gx), round(gy)])
                ed["barrier_rect"] = None
                ed["barrier_cur"] = None
                self.ed_dirty = True
                return
            # Plain click starts a rectangle drag (finished on
            # release by ed_release).
            ed["barrier_poly"] = None
            ed["barrier_rect"] = [round(gx), round(gy)]
            ed["barrier_cur"] = [round(gx), round(gy)]
            self.ed_dirty = True
            return
        elif tool == "delbarrier":
            if shift:
                if ed["delbarrier_poly"] is None:
                    ed["delbarrier_poly"] = []
                ed["delbarrier_poly"].append([round(gx), round(gy)])
                ed["delbarrier_rect"] = None
                ed["delbarrier_cur"] = None
                self.ed_dirty = True
                return
            ed["delbarrier_poly"] = None
            ed["delbarrier_rect"] = [round(gx), round(gy)]
            ed["delbarrier_cur"] = [round(gx), round(gy)]
            self.ed_dirty = True
            return
        elif tool == "erase":
            for i, p in enumerate(ed["planets"]):
                if math.hypot(gx - p["x"], gy - p["y"]) <= p["r"] + 4:
                    del ed["planets"][i]
                    self._ed_remap_after_delete({"planet": {i}})
                    ed["sel"] = []
                    ed["motion_sel"] = None   # indices just shifted
                    self.ed_dirty = True
                    return
            for i, st in enumerate(ed["starts"]):
                sx, sy = mover_xy(st)
                if math.hypot(gx - sx, gy - sy) <= 16:
                    if len(ed["starts"]) <= 1:
                        self.message = ("A level needs a start pad - "
                            "add another pad first to delete this one.")
                        return
                    del ed["starts"][i]
                    self._ed_remap_after_delete({"start": {i}})
                    ed["sel"] = []
                    ed["motion_sel"] = None
                    ed["drag"] = None
                    self.ed_dirty = True
                    return
            for i, tg in enumerate(ed["targets"]):
                tx, ty = mover_xy(tg)
                if math.hypot(gx - tx, gy - ty) <= DOCK_RADIUS + 4:
                    if len(ed["targets"]) <= 1:
                        self.message = ("A level needs a dock - "
                            "add another dock first to delete this one.")
                        return
                    del ed["targets"][i]
                    self._ed_remap_after_delete({"target": {i}})
                    ed["sel"] = []
                    ed["motion_sel"] = None
                    ed["drag"] = None
                    self.ed_dirty = True
                    return
            for i, cr in enumerate(ed["cores"]):
                cx, cy = mover_xy(cr)
                if math.hypot(gx - cx, gy - cy) <= 14:
                    del ed["cores"][i]
                    self._ed_remap_after_delete({"core": {i}})
                    ed["sel"] = []
                    ed["motion_sel"] = None   # indices just shifted
                    self.ed_dirty = True
                    return
            for i, fu in enumerate(ed["fuel"]):
                fx, fy = mover_xy(fu)
                if math.hypot(gx - fx, gy - fy) <= 14:
                    del ed["fuel"][i]
                    self._ed_remap_after_delete({"fuel": {i}})
                    ed["sel"] = []
                    ed["motion_sel"] = None   # indices just shifted
                    self.ed_dirty = True
                    return
            for i, w in enumerate(ed["wormholes"]):
                ax, ay, bx, by = _wormhole_base(w)
                if math.hypot(gx - ax, gy - ay) <= 20 or \
                        math.hypot(gx - bx, gy - by) <= 20:
                    del ed["wormholes"][i]
                    self._ed_remap_after_delete({"wormhole": {i}})
                    ed["sel"] = []
                    ed["motion_sel"] = None
                    self.ed_dirty = True
                    return
            for b in ed["barriers"]:
                if point_in_polygon(gx, gy, _barrier_poly(b)):
                    self.message = ("Erase can't remove a barrier - "
                                    "use Del Bar to cut it away.")
                    self.ed_dirty = True
                    return
            ed["worm_next"] = None
        self.ed_dirty = True

    def _ed_finish_shape(self):
        """Close a pending Shape-tool polygon into a custom-shaped
        planet, centered on the polygon's centroid. Kept only if it
        is a real 2D shape."""
        ed = self.editor
        if ed is None:
            return
        pts = ed["shape_poly"]
        ed["shape_poly"] = None
        if pts is None:
            return
        pts = clean_poly(pts)
        if len(pts) < 3 or abs(polygon_area(pts)) < SHAPE_MIN_AREA:
            return   # two points is a line, and a line is no planet
        if not polygon_is_simple(pts):
            return   # a bowtie is not a real shape
        cx = sum(q[0] for q in pts) / len(pts)
        cy = sum(q[1] for q in pts) / len(pts)
        offsets = [[round(q[0] - cx, 1), round(q[1] - cy, 1)]
                   for q in pts]
        r = max(math.hypot(dx, dy) for dx, dy in offsets)
        if r < 12:
            return   # too small to fly around
        if r > PLANET_R_MAX:
            # scale the whole polygon down uniformly about its
            # centroid so the bounding radius is the cap: the
            # stored "r" was clamped but the offsets were not,
            # so a big drawn shape used to bypass the cap
            # entirely (true radius 334 with r stored as 100)
            f = PLANET_R_MAX / r
            offsets = [[round(dx * f, 1), round(dy * f, 1)]
                       for dx, dy in offsets]
            r = PLANET_R_MAX
        n = len(ed["planets"])
        if n >= 24:
            # the Planet tool's cap applies to shaped planets too:
            # a 25th planet would be silently dropped on save
            self.message = "At most 24 planets."
            self.ed_dirty = True
            return
        cand = {"x": round(cx), "y": round(cy),
                "r": round(min(r, 100.0)), "shape": offsets}
        covered = self._ed_planet_covers_pad_dock(ed, cand)
        if covered is not None:
            self.message = f"A planet can't cover a {covered}."
            self.ed_dirty = True
            return
        ed["planets"].append(
            {"x": cand["x"], "y": cand["y"], "r": cand["r"],
             "color": PLANET_COLORS[n % len(PLANET_COLORS)],
             "label": self._ed_free_planet_label(ed, "S"),
             "shape": offsets})
        ed["sel"] = [("planet", n)]
        ed["motion_sel"] = ("planet", n)
        self.ed_dirty = True

    def _ed_finish_barrier_poly(self, erase):
        """Finish a pending barrier polygon (Shift released): the
        shape is closed by joining the last point back to the
        first, and kept only if it is a real 2D shape."""
        ed = self.editor
        if ed is None:
            return
        key = "delbarrier_poly" if erase else "barrier_poly"
        pts = ed[key]
        ed[key] = None
        if pts is None:
            return
        pts = clean_poly(pts)
        if len(pts) < 3 or abs(polygon_area(pts)) < BARRIER_MIN_AREA:
            return   # two points is a line, and a line is no barrier
        if not polygon_is_simple(pts):
            return   # a bowtie is not a real shape
        if erase:
            old = ed["barriers"]
            ed["barriers"] = erase_from_barriers(old, pts)
            if ed["barriers"] != old:
                # pieces shifted/split: no index can be trusted
                ed["sel"] = []
                ed["motion_sel"] = None
                ed["orbit_barrier"] = None
                ed["path_barrier"] = None
        else:
            if len(ed["barriers"]) >= BARRIER_MAX:
                return
            for mv in list(ed["starts"]) + list(ed["targets"]):
                mx, my = mover_xy(mv)
                if point_in_polygon(mx, my, pts):
                    return   # a barrier on a pad or dock breaks the level
            ed["barriers"].append(
                {"poly": pts,
                 "label": self._ed_free_barrier_label(ed)})
            ed["sel"] = [("barrier", len(ed["barriers"]) - 1)]
            ed["motion_sel"] = ("barrier", len(ed["barriers"]) - 1)
        self.ed_dirty = True

    def _ed_finish_barrier_rect(self, erase):
        """Finish a rectangle drag (mouse released). A drag that is a
        straight line - no width or no height - makes no barrier."""
        ed = self.editor
        if ed is None:
            return
        key = "delbarrier_rect" if erase else "barrier_rect"
        curkey = "delbarrier_cur" if erase else "barrier_cur"
        start = ed[key]
        cur = ed[curkey]
        ed[key] = None
        ed[curkey] = None
        if start is None or cur is None:
            return
        x0, y0 = start
        x1, y1 = cur
        if abs(x1 - x0) < 8 or abs(y1 - y0) < 8:
            return
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        if erase:
            old = ed["barriers"]
            ed["barriers"] = erase_from_barriers(old,
                                                 (x0, y0, x1, y1))
            if ed["barriers"] != old:
                # pieces shifted/split: no index can be trusted
                ed["sel"] = []
                ed["motion_sel"] = None
                ed["orbit_barrier"] = None
                ed["path_barrier"] = None
        else:
            if len(ed["barriers"]) >= BARRIER_MAX:
                return
            pts = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
            for mv in list(ed["starts"]) + list(ed["targets"]):
                mx, my = mover_xy(mv)
                if point_in_polygon(mx, my, pts):
                    return   # a barrier on a pad or dock breaks the level
            ed["barriers"].append(
                {"poly": pts,
                 "label": self._ed_free_barrier_label(ed)})
            ed["sel"] = [("barrier", len(ed["barriers"]) - 1)]
            ed["motion_sel"] = ("barrier", len(ed["barriers"]) - 1)
        self.ed_dirty = True

    def _on_shift_release(self, _event):
        """Releasing Shift finishes a pending barrier polygon - or a
        pending custom-shape polygon: the shape is closed by joining
        the last point back to the first."""
        if self.mode != "editor" or self.editor is None:
            return
        w = self.root.focus_get()
        if isinstance(w, (tk.Entry, tk.Text)):
            return
        tool = self.ed_tool.get()
        if tool == "barrier" and self.editor["barrier_poly"]:
            before = self._ed_snapshot()
            self._ed_finish_barrier_poly(erase=False)
            self._ed_push_if_changed(before)
        elif tool == "delbarrier" and self.editor["delbarrier_poly"]:
            before = self._ed_snapshot()
            self._ed_finish_barrier_poly(erase=True)
            self._ed_push_if_changed(before)
        elif tool == "shape" and self.editor["shape_poly"]:
            before = self._ed_snapshot()
            self._ed_finish_shape()
            self._ed_push_if_changed(before)

    def _ed_tool_changed(self, *_args):
        """Switching tools drops any half-drawn barrier (a rectangle
        drag or a polygon in progress) - it belongs to the old tool -
        and any half-placed wormhole mouth or custom shape. A real
        tool switch also drops the selection and any in-progress drag
        (they belong to the old tool); restoring the same tool after
        a UI rebuild does not, and neither does writing the same
        tool again (e.g. clicking the already-active toolbar button
        - Tk's radiobutton invoke() writes the variable even when
        the value is unchanged, so the write trace fires)."""
        ed = self.editor
        cur = self.ed_tool.get()
        if ed is None:
            # No editor open: nothing to clear, but still record
            # the tool, so the first write after re-entry compares
            # against what was last written instead of a stale
            # value (a real switch after re-entry clears, a
            # same-value write keeps the work).
            self._ed_prev_tool = cur
            return
        if getattr(self, "_ed_restoring_tool", False):
            # A UI rebuild restores the tool with ed_tool.set() -
            # that is not a tool switch, so the half-drawn work
            # stays. Still record the tool, so the next real switch
            # compares against it, and mark the editor dirty as
            # any tool write does.
            self._ed_prev_tool = cur
            self.ed_dirty = True
            return
        prev = getattr(self, "_ed_prev_tool", None)
        if prev is None:
            # First-ever write: there is no previous tool to
            # compare against, so this cannot be a switch - keep
            # any half-drawn work, the selection and the drag.
            # Still mark the editor dirty, as any tool write does.
            # (The guarded rebuild restore above returns before
            # reaching here, so this does not change its
            # behaviour.)
            self._ed_prev_tool = cur
            self.ed_dirty = True
            return
        elif cur != prev:
            self._ed_prev_tool = cur
            self._ed_flush_drag_undo()
            # Commit typed-but-uncommitted box values while the
            # selection they belong to still exists (the canvas-
            # press commit): the tool radiobuttons are
            # takefocus=0, so no FocusOut fires before a switch,
            # and clearing the selection first silently dropped
            # a typed Size/Mass/Orbit/Path/Pulse/Deg.
            self._ed_commit_all_boxes()
            ed["sel"] = []
            ed["motion_sel"] = None
            ed["drag"] = None
            ed["marquee"] = None
            ed["marquee_add"] = False
            ed["_marquee_prev_sel"] = None
            ed["_marquee_prev_motion"] = None
        else:
            # Same tool written again - e.g. clicking the
            # already-active toolbar button: Tk's radiobutton
            # invoke() writes the variable even when the value
            # is unchanged, so the write trace fires. That is
            # not a tool switch: keep the half-drawn work, the
            # selection and the drag. Still mark the editor
            # dirty, as any tool write does. (The guarded
            # rebuild restore above returns before reaching
            # here, so this does not change its behaviour.)
            self.ed_dirty = True
            return
        ed["worm_next"] = None
        ed["orbit_next"] = None
        ed["path_next"] = None
        ed["barrier_poly"] = None
        ed["barrier_rect"] = None
        ed["barrier_cur"] = None
        ed["delbarrier_poly"] = None
        ed["delbarrier_rect"] = None
        ed["delbarrier_cur"] = None
        ed["shape_poly"] = None
        ed["orbit_mover"] = None
        ed["path_mover"] = None
        ed["orbit_barrier"] = None
        ed["path_barrier"] = None
        ed["orbit_core"] = None
        ed["path_core"] = None
        ed["orbit_fuel"] = None
        ed["path_fuel"] = None
        ed["orbit_wormhole"] = None
        ed["path_wormhole"] = None
        self.ed_dirty = True

    def ed_drag(self, gx, gy):
        ed = self.editor
        if ed is None:
            return
        if ed["barrier_rect"] is not None:
            ed["barrier_cur"] = [round(max(10.0, min(WIDTH - 10.0, gx))),
                                 round(max(10.0, min(HEIGHT - 10.0, gy)))]
            self.ed_dirty = True
            return
        if ed["delbarrier_rect"] is not None:
            ed["delbarrier_cur"] = [round(max(10.0, min(WIDTH - 10.0, gx))),
                                    round(max(10.0, min(HEIGHT - 10.0, gy)))]
            self.ed_dirty = True
            return
        if ed.get("marquee") is not None:
            # a marquee drag only moves the rubber-band corner;
            # the selection is settled on release, and a marquee
            # is never an undo step
            ed["marquee"][2] = round(max(10.0, min(WIDTH - 10.0, gx)))
            ed["marquee"][3] = round(max(10.0, min(HEIGHT - 10.0, gy)))
            self.ed_dirty = True
            return
        if ed["drag"] is None:
            return
        if ed.get("_drag_before") is None:
            # a drag is one undo step, but the snapshot is only
            # pushed on release when the content actually
            # changed (see _ed_flush_drag_undo): a zero-movement
            # drag or a drag refused at every step pushes
            # nothing, so undo never replays a no-op
            ed["_drag_before"] = self._ed_snapshot()
        kind, didx = ed["drag"]
        gx = max(30.0, min(WIDTH - 30.0, gx))
        gy = max(30.0, min(HEIGHT - 30.0, gy))
        if len(ed.get("sel") or []) > 1:
            # a multi-selection drag shifts every selected item by
            # the pointer's move since the last drag event, one
            # undo step for the whole drag (snapshot above)
            if ed.get("drag_x") is None:
                ed["drag_x"] = round(gx)
                ed["drag_y"] = round(gy)
                return
            dx = round(gx) - ed["drag_x"]
            dy = round(gy) - ed["drag_y"]
            if dx or dy:
                self._ed_shift_selection(dx, dy, (kind, didx))
                ed["drag_x"] = round(gx)
                ed["drag_y"] = round(gy)
            self.ed_dirty = True
            return
        anchor = None
        if kind in ("planet", "start", "target", "core", "fuel"):
            if ed.get("drag_x") is None:
                ed["drag_x"] = round(gx)
                ed["drag_y"] = round(gy)
                self.ed_dirty = True
                return
            dx = round(gx) - ed["drag_x"]
            dy = round(gy) - ed["drag_y"]
            # the anchor only advances when the branch below
            # accepts the move (see the end of ed_drag): a
            # refused step freezes it, so retreating the pointer
            # recomputes the target from the grab offset and the
            # item slides back out the way it came, ending home
            # when the pointer does - never overshooting past it
            anchor = (round(gx), round(gy))
            if not dx and not dy:
                self.ed_dirty = True
                return
            lst = {"planet": ed["planets"], "start": ed["starts"],
                   "target": ed["targets"], "core": ed["cores"],
                   "fuel": ed["fuel"]}[kind]
            if not 0 <= didx < len(lst):
                return
            if kind == "planet":
                ox, oy = lst[didx]["x"], lst[didx]["y"]
            else:
                ox, oy = mover_xy(lst[didx])
            gx = max(30.0, min(WIDTH - 30.0, ox + dx))
            gy = max(30.0, min(HEIGHT - 30.0, oy + dy))
        if kind == "planet":
            # Dragging a planet is refused over a pad or dock,
            # the mirror of the pad/dock drag refusing a planet:
            # the move is worked out on a copy and only committed
            # when no pad/dock ends up inside the crash radius
            if didx >= len(ed["planets"]):
                return
            p = copy.deepcopy(ed["planets"][didx])
            if "path" in p:
                # Dragging a pathed planet moves its whole route.
                dx, dy = gx - p["x"], gy - p["y"]
                p["path"]["pts"] = [
                    [round(max(0.0, min(WIDTH, qx + dx))),
                     round(max(0.0, min(HEIGHT, qy + dy)))]
                    for (qx, qy) in p["path"]["pts"]]
                p["x"] = round(gx)
                p["y"] = round(gy)
            elif "orbit" in p:
                # Dragging an orbiting planet moves its whole orbit.
                orb = p["orbit"]
                orb["cx"] = round(max(0.0, min(WIDTH, orb["cx"]
                                               + (gx - p["x"]))))
                orb["cy"] = round(max(0.0, min(HEIGHT, orb["cy"]
                                               + (gy - p["y"]))))
                self._ed_sync_orbit_pos(p)
            else:
                p["x"] = round(gx)
                p["y"] = round(gy)
            for mv in ed["starts"] + ed["targets"]:
                mx, my = mover_xy(mv)
                if _ed_planet_covers(p, mx, my):
                    return
            ed["planets"][didx] = p
        elif kind in ("start", "target"):
            # Dragging a pad/dock moves it (refused inside a barrier
            # or a planet's crash radius, like placing one). A moving
            # pad/dock drags its whole orbit or path along with it.
            lst = ed["starts"] if kind == "start" else ed["targets"]
            if didx >= len(lst):
                return
            if point_in_barriers(gx, gy, barriers_at(ed["barriers"],
                                                      0.0)) \
                    or _ed_on_planet(ed, gx, gy) \
                    or self._ed_on_wormhole_mouth(ed, gx, gy):
                return
            mv = lst[didx]
            ox, oy = mover_xy(mv)
            dx, dy = round(gx) - ox, round(gy) - oy
            if isinstance(mv, dict):
                mv["x"] = round(gx)
                mv["y"] = round(gy)
                if "orbit" in mv:
                    mv["orbit"]["cx"] = round(mv["orbit"]["cx"] + dx)
                    mv["orbit"]["cy"] = round(mv["orbit"]["cy"] + dy)
                if "path" in mv:
                    mv["path"]["pts"] = [
                        [round(max(0.0, min(WIDTH, qx + dx))),
                         round(max(0.0, min(HEIGHT, qy + dy)))]
                        for (qx, qy) in mv["path"]["pts"]]
            else:
                lst[didx] = {"x": round(gx), "y": round(gy)}
        elif kind in ("core", "fuel"):
            # Dragging a core/fuel into a wormhole mouth's gap is
            # refused, the same rule the Core/Fuel tools enforce:
            # the move is worked out on a copy and only committed
            # when the pickup keeps its clearance
            lst = ed["cores"] if kind == "core" else ed["fuel"]
            if didx >= len(lst):
                return
            entry = copy.deepcopy(lst[didx])
            if isinstance(entry, dict):
                ox, oy = mover_xy(entry)
                dx, dy = round(gx) - ox, round(gy) - oy
                entry["x"] = round(gx)
                entry["y"] = round(gy)
                if "orbit" in entry:
                    entry["orbit"]["cx"] = round(
                        entry["orbit"]["cx"] + dx)
                    entry["orbit"]["cy"] = round(
                        entry["orbit"]["cy"] + dy)
                if "path" in entry:
                    entry["path"]["pts"] = [
                        [round(max(0.0, min(WIDTH, qx + dx))),
                         round(max(0.0, min(HEIGHT, qy + dy)))]
                        for (qx, qy) in entry["path"]["pts"]]
            else:
                entry = [round(gx), round(gy)]
            px, py = _pickup_pos(entry, 0.0)
            r = core_r(entry) if kind == "core" else fuel_r(entry)
            if _wormhole_pickup_need(px, py, ed["wormholes"],
                                     r) is not None:
                return
            lst[didx] = entry
        elif kind == "barrier":
            # Dragging a barrier moves the whole polygon as one
            # unit. The shift is the pointer's move since the last
            # drag event (the grab point, not the item's center),
            # so the item never jumps under the cursor.
            # _ed_shift_item moves the orbit/path specs along with
            # the item, and the field clamp keeps the whole item
            # inside 960x600. A shift that would cover a pad or
            # dock is refused (the same rule the barrier finishes
            # enforce); the drag anchor still advances, so the
            # barrier can slide back out the way it came.
            lst = ed["barriers"]
            if didx >= len(lst):
                return
            if ed.get("drag_x") is None:
                ed["drag_x"] = round(gx)
                ed["drag_y"] = round(gy)
                return
            dx = round(gx) - ed["drag_x"]
            dy = round(gy) - ed["drag_y"]
            if dx or dy:
                entry = copy.deepcopy(lst[didx])
                self._ed_shift_item(kind, entry, dx, dy)
                self._ed_clamp_item_to_field(kind, entry)
                poly = _barrier_poly(entry)
                covered = any(
                    point_in_polygon(*mover_xy(mv), poly)
                    for mv in ed["starts"] + ed["targets"])
                if not covered:
                    lst[didx] = entry
                ed["drag_x"] = round(gx)
                ed["drag_y"] = round(gy)
        elif kind == "wormhole":
            # Sel-drag moves ONLY the grabbed mouth: its stored
            # position and its own orbit/path ride the drag delta,
            # and the other mouth never moves - neither its
            # position nor its motion specs. A plain 4-tuple
            # becomes a per-mouth dict first (same conversion the
            # Pulse tool does), so the unmoved mouth keeps its
            # exact coordinates; the conversion happens here,
            # inside the undoable drag step, so a press that never
            # becomes a drag changes nothing. A shift that would
            # put the mouth inside a core/fuel gap is refused,
            # the mirror of the core/fuel drag rule; the drag
            # anchor still advances either way.
            lst = ed["wormholes"]
            if didx >= len(lst):
                return
            mouth = ed.get("drag_mouth")
            if mouth not in ("a", "b"):
                return
            if ed.get("drag_x") is None:
                ed["drag_x"] = round(gx)
                ed["drag_y"] = round(gy)
                return
            dx = round(gx) - ed["drag_x"]
            dy = round(gy) - ed["drag_y"]
            if dx or dy:
                w = copy.deepcopy(lst[didx])
                if not isinstance(w, dict):
                    ax, ay, bx, by = _wormhole_base(w)
                    w = {"a": {"x": ax, "y": ay},
                         "b": {"x": bx, "y": by}}
                mv = w[mouth]
                if not isinstance(mv, dict):
                    ax, ay, bx, by = _wormhole_base(w)
                    mv = {"x": ax if mouth == "a" else bx,
                          "y": ay if mouth == "a" else by}
                    w[mouth] = mv
                self._ed_offset_mover(mv, dx, dy)
                self._ed_clamp_mover_to_field(mv)
                mx, my = mover_xy(mv)
                wr = wormhole_r(w)
                in_gap = False
                for key, get_r in (("cores", core_r),
                                   ("fuel", fuel_r)):
                    for entry in ed[key]:
                        ex, ey = _pickup_pos(entry, 0.0)
                        if math.hypot(mx - ex, my - ey) \
                                < wr + get_r(entry) + 5:
                            in_gap = True
                            break
                    if in_gap:
                        break
                if not in_gap:
                    # a mouth dragged onto a pad/dock is refused
                    # too, the mirror of the Wormhole tool
                    for mv2 in ed["starts"] + ed["targets"]:
                        px, py = mover_xy(mv2)
                        if math.hypot(mx - px, my - py) < wr:
                            in_gap = True
                            break
                if not in_gap:
                    lst[didx] = w
                ed["drag_x"] = round(gx)
                ed["drag_y"] = round(gy)
        else:
            return  # unknown drag kind: nothing to move
        if anchor is not None:
            ed["drag_x"], ed["drag_y"] = anchor
        self.ed_dirty = True

    def _ed_shift_selection(self, dx, dy, grabbed):
        """Shift every selected item by (dx, dy) for a
        multi-selection drag. The wormhole under the pointer
        follows the single-mouth rule (only its grabbed mouth
        moves); every other selected wormhole moves as a whole
        pair; barriers move whole, planets / pads / docks / cores
        / fuel shift with their orbit or path. Every kind is
        clamped into the field as one item, cores and pads
        included - an unclamped core could be dragged off the
        field and left unclickable.

        Placement rules are checked against the FINAL positions
        of everything, never mid-shift: a pad dragged together
        with its planet keeps their relative geometry and is not
        refused for crossing the planet's old spot, whatever the
        selection order. An item whose final spot breaks a rule
        (pad/dock inside a barrier or on a planet, core/fuel in
        a wormhole mouth's gap - the same refusals the tools,
        paste and single drags enforce) stays put while the rest
        still move; when the covering item is the one that moved
        and the covered one did not, the covering item stays
        instead. Pre-existing violations between unmoved items
        are left alone."""
        ed = self.editor
        lists = {"planet": ed["planets"], "start": ed["starts"],
                 "target": ed["targets"], "core": ed["cores"],
                 "fuel": ed["fuel"], "wormhole": ed["wormholes"],
                 "barrier": ed["barriers"]}
        # phase 1: the proposed final item for every selected
        # item, shifted and clamped on a deep copy
        proposed = {}
        for kind, idx in list(ed.get("sel") or []):
            lst = lists.get(kind)
            if lst is None or idx >= len(lst):
                continue
            item = copy.deepcopy(lst[idx])
            if kind == "wormhole" and (kind, idx) == grabbed:
                mouth = ed.get("drag_mouth")
                if mouth not in ("a", "b"):
                    continue
                if not isinstance(item, dict):
                    ax, ay, bx, by = _wormhole_base(item)
                    item = {"a": {"x": ax, "y": ay},
                            "b": {"x": bx, "y": by}}
                mv = item[mouth]
                if not isinstance(mv, dict):
                    ax, ay, bx, by = _wormhole_base(item)
                    mv = {"x": ax if mouth == "a" else bx,
                          "y": ay if mouth == "a" else by}
                    item[mouth] = mv
                self._ed_offset_mover(mv, dx, dy)
                self._ed_clamp_mover_to_field(mv)
            else:
                self._ed_shift_item(kind, item, dx, dy)
                self._ed_clamp_item_to_field(kind, item)
            proposed[(kind, idx)] = item
        # phase 2: placement validation against final positions.
        # Reverting one item can expose another violation (a pad
        # that stays put under a barrier that moved over its old
        # spot), so re-check until a full pass reverts nothing;
        # each pass reverts at most one item, so it terminates.
        reverted = set()

        def final_item(kind, i):
            if (kind, i) in proposed and (kind, i) not in reverted:
                return proposed[(kind, i)]
            return lists[kind][i]

        def moved(kind, i):
            return (kind, i) in proposed \
                and (kind, i) not in reverted

        while True:
            culprit = None
            # pads/docks inside a barrier or on a planet
            barrier_polys = barriers_at(
                [final_item("barrier", j)
                 for j in range(len(ed["barriers"]))], 0.0)
            for kind in ("start", "target"):
                for i in range(len(lists[kind])):
                    x, y = mover_xy(final_item(kind, i))
                    cover = None
                    for j, poly in enumerate(barrier_polys):
                        if point_in_polygon(x, y, poly):
                            cover = ("barrier", j)
                            break
                    if cover is None:
                        for j in range(len(ed["planets"])):
                            if _ed_planet_covers(
                                    final_item("planet", j), x, y):
                                cover = ("planet", j)
                                break
                    if cover is None:
                        continue
                    if moved(kind, i):
                        culprit = (kind, i)
                    elif moved(*cover):
                        culprit = cover
                    if culprit is not None:
                        break
                if culprit is not None:
                    break
            # cores/fuel inside a wormhole mouth's gap
            if culprit is None:
                wormholes = [final_item("wormhole", j)
                             for j in range(len(ed["wormholes"]))]
                for kind in ("core", "fuel"):
                    get_r = core_r if kind == "core" else fuel_r
                    for i in range(len(lists[kind])):
                        entry = final_item(kind, i)
                        x, y = _pickup_pos(entry, 0.0)
                        r = get_r(entry)
                        if _wormhole_pickup_need(
                                x, y, wormholes, r) is None:
                            continue
                        if moved(kind, i):
                            culprit = (kind, i)
                        else:
                            for j, w in enumerate(wormholes):
                                if not moved("wormhole", j):
                                    continue
                                req = wormhole_r(w) + r + 5
                                ax, ay, bx, by = wormholes_at(
                                    [w], 0.0)[0]
                                if math.hypot(x - ax, y - ay) < req \
                                        or math.hypot(
                                            x - bx, y - by) < req:
                                    culprit = ("wormhole", j)
                                    break
                        if culprit is not None:
                            break
                    if culprit is not None:
                        break
            # pads/docks inside a wormhole mouth's warp radius
            if culprit is None:
                wormholes = [final_item("wormhole", j)
                             for j in range(len(ed["wormholes"]))]
                for kind in ("start", "target"):
                    for i in range(len(lists[kind])):
                        x, y = mover_xy(final_item(kind, i))
                        cover = None
                        for j, w in enumerate(wormholes):
                            ax, ay, bx, by = _wormhole_base(w)
                            wr = wormhole_r(w)
                            if math.hypot(x - ax, y - ay) < wr \
                                    or math.hypot(x - bx, y - by) < wr:
                                cover = ("wormhole", j)
                                break
                        if cover is None:
                            continue
                        if moved(kind, i):
                            culprit = (kind, i)
                        elif moved(*cover):
                            culprit = cover
                        if culprit is not None:
                            break
                    if culprit is not None:
                        break
            if culprit is None:
                break
            reverted.add(culprit)
        for (kind, idx), item in proposed.items():
            if (kind, idx) not in reverted:
                lists[kind][idx] = item

    def ed_release(self, _x, _y):
        if self.editor is None:
            return
        self._ed_flush_drag_undo()
        self.editor["drag"] = None
        self.editor["drag_x"] = None
        self.editor["drag_y"] = None
        self.editor["drag_mouth"] = None
        if self.editor.get("marquee") is not None:
            # settle the marquee: a press-release with almost no
            # movement is a click (plain click on empty canvas
            # deselects, Shift+click on empty changes nothing);
            # a real box replaces the selection, or adds to it
            # when Shift was held. Selecting is never an undo step.
            x0, y0, x1, y1 = self.editor["marquee"]
            add = bool(self.editor.get("marquee_add"))
            self.editor["marquee"] = None
            self.editor["marquee_add"] = False
            self.editor["_marquee_prev_sel"] = None
            self.editor["_marquee_prev_motion"] = None
            if max(abs(x1 - x0), abs(y1 - y0)) < 4:
                if not add:
                    self.editor["sel"] = []
                    self.editor["motion_sel"] = None
            else:
                bx0, by0 = min(x0, x1), min(y0, y1)
                bx1, by1 = max(x0, x1), max(y0, y1)
                picked = self._ed_marquee_pick(bx0, by0, bx1, by1)
                added = not add
                if add:
                    cur = list(self.editor["sel"])
                    for s in picked:
                        if s not in cur:
                            cur.append(s)
                            added = True
                    self.editor["sel"] = cur
                else:
                    self.editor["sel"] = picked
                # Shift+marquee that added nothing is not a new
                # selection: keep the motion target the user had
                # grabbed instead of resetting it to the primary
                prim = self._ed_primary_sel() if added else None
                if not added:
                    pass
                elif prim is not None and prim[0] == "wormhole" \
                        and prim[1] < len(self.editor["wormholes"]):
                    # the motion target is the mouth that is
                    # actually inside the box, not always "a" -
                    # unless this wormhole was already the motion
                    # target (Shift+marquee adding items around
                    # it): then its mouth stays, even when that
                    # mouth is outside the new box
                    prev = self.editor.get("motion_sel")
                    if prev is not None and prev[0] == "wormhole" \
                            and prev[1][0] == prim[1]:
                        mouth = prev[1][1]
                    else:
                        ax, ay, bx, by = _wormhole_base(
                            self.editor["wormholes"][prim[1]])
                        mouth = "a" if bx0 <= ax <= bx1 \
                            and by0 <= ay <= by1 else "b"
                    self.editor["motion_sel"] = ("wormhole",
                                                 (prim[1], mouth))
                else:
                    self.editor["motion_sel"] = (
                        self._ed_motion_sel_for(*prim)
                        if prim is not None else None)
            self.ed_dirty = True
        if self.editor["barrier_rect"] is not None:
            before = self._ed_snapshot()
            self._ed_finish_barrier_rect(erase=False)
            self._ed_push_if_changed(before)
        elif self.editor["delbarrier_rect"] is not None:
            before = self._ed_snapshot()
            self._ed_finish_barrier_rect(erase=True)
            self._ed_push_if_changed(before)

    def ed_delete_selection(self):
        """Delete every selected object (Delete / Backspace in the
        editor), one undo step. The last pad and the last dock
        cannot be deleted - a level needs one of each - so a
        delete that would leave zero pads or zero docks is refused
        whole, with the usual message."""
        if self.mode != "editor":
            return
        ed = self.editor
        if ed is None:
            return
        sels = self._ed_selections()
        if not sels:
            return
        n_start = sum(1 for k, _i, _it in sels if k == "start")
        n_target = sum(1 for k, _i, _it in sels if k == "target")
        if n_start and len(ed["starts"]) - n_start < 1:
            self.message = "A level needs a start pad - " \
                "add another pad first to delete this one."
            return
        if n_target and len(ed["targets"]) - n_target < 1:
            self.message = "A level needs a dock - " \
                "add another dock first to delete this one."
            return
        lists = {"planet": ed["planets"], "start": ed["starts"],
                 "target": ed["targets"], "core": ed["cores"],
                 "fuel": ed["fuel"], "wormhole": ed["wormholes"],
                 "barrier": ed["barriers"]}
        # Delete mid-drag: settle the drag's undo step first, so
        # one Ctrl+Z restores the item at its drag spot and the
        # next returns it home - never a skipped position. A
        # refused delete (above) leaves the drag untouched.
        self._ed_flush_drag_undo()
        self.ed_push_undo()
        by_kind = {}
        for kind, idx, _it in sels:
            by_kind.setdefault(kind, []).append(idx)
        for kind, idxs in by_kind.items():
            lst = lists[kind]
            # delete high indices first so the low ones keep
            # their meaning
            for idx in sorted(idxs, reverse=True):
                if idx < len(lst):
                    del lst[idx]
        # pending Orbit/Path arms follow their item to its new
        # index (or drop if it was deleted); the selection and
        # motion target clear, as before
        self._ed_remap_after_delete(
            {kind: set(idxs) for kind, idxs in by_kind.items()})
        ed["sel"] = []
        ed["motion_sel"] = None
        ed["drag"] = None
        ed["drag_x"] = None
        ed["drag_y"] = None
        ed["drag_mouth"] = None
        self.ed_dirty = True

    # ---------------------------------------------------------------
    # Editor clipboard: Copy / Paste / Duplicate (buttons + Ctrl+C /
    # Ctrl+V / Ctrl+D). The clipboard is transient state, like the
    # selection: it is NOT part of the undo snapshots, so undo/redo
    # never clears it, and a scale change carries it through the
    # rebuild (see _rebuild_ui_inner). A paste is one undo step.
    # ---------------------------------------------------------------
    _ED_CLIP_DX = 24
    _ED_CLIP_DY = 24

    def _ed_primary_sel(self):
        """The primary selection (first in the list) as (kind,
        index), or None when nothing is selected. The boxes, the
        numbered-core toggle and the rename dialog all work on the
        primary selection; the rest of the selection only matters
        for delete / copy / paste / drag."""
        ed = self.editor
        if ed is None:
            return None
        sel = ed.get("sel") or []
        return sel[0] if sel else None

    def _ed_selections(self):
        """All current selections as [(kind, index, item)], skipping
        stale ones, in selection order (the press / marquee order
        they were picked in)."""
        ed = self.editor
        if ed is None:
            return []
        lists = {"planet": ed["planets"], "start": ed["starts"],
                 "target": ed["targets"], "core": ed["cores"],
                 "fuel": ed["fuel"], "wormhole": ed["wormholes"],
                 "barrier": ed["barriers"]}
        out = []
        for kind, idx in (ed.get("sel") or []):
            lst = lists.get(kind)
            if lst is None or idx >= len(lst):
                continue
            out.append((kind, idx, lst[idx]))
        return out

    def _ed_selected(self):
        """The primary selection as (kind, index, item), or None
        when nothing is selected or the selection is stale."""
        sels = self._ed_selections()
        return sels[0] if sels else None

    @staticmethod
    def _ed_motion_sel_for(kind, idx, mouth=None):
        """The motion_sel value for an item: the thing the speed
        boxes edit when this item is the one just picked."""
        if kind == "planet":
            return ("planet", idx)
        if kind in ("start", "target"):
            return ("mover", (kind, idx))
        if kind == "wormhole":
            return ("wormhole", (idx, mouth if mouth in ("a", "b")
                                 else "a"))
        return (kind, idx)

    @staticmethod
    def _ed_motion_sel_item(motion_sel):
        """The (kind, index) a motion_sel value points at, or None:
        the inverse of _ed_motion_sel_for, mouth and mover
        wrapping stripped - so "is the motion target this item?"
        works whichever wormhole mouth was clicked."""
        if not motion_sel:
            return None
        kind, ref = motion_sel
        if kind == "mover":
            return ref
        if kind == "wormhole":
            return ("wormhole", ref[0])
        return (kind, ref)

    def _ed_hit_test(self, gx, gy):
        """The editor item under (gx, gy) as (kind, index, mouth),
        or None on empty canvas. Same order and radii as the old
        Select branch: planets, pads, docks, cores, fuel,
        wormholes (mouth is \"a\" / \"b\"), barriers."""
        ed = self.editor
        for i, p in enumerate(ed["planets"]):
            if p.get("shape"):
                # a shaped planet is its polygon, not its bounding
                # circle (the Rotate tool tests the polygon too):
                # clicking the empty corner of the bounding box
                # starts a marquee instead of grabbing the planet.
                # The same +4 px grab tolerance round planets get.
                pts = shape_abs_points(p["x"], p["y"], p["shape"])
                if point_in_polygon(gx, gy, pts) \
                        or dist_to_poly(gx, gy, pts) <= 4:
                    return ("planet", i, None)
            elif math.hypot(gx - p["x"], gy - p["y"]) <= p["r"] + 4:
                return ("planet", i, None)
        for si, st in enumerate(ed["starts"]):
            sx, sy = mover_xy(st)
            if math.hypot(gx - sx, gy - sy) <= max(16, pad_r(st) + 4):
                return ("start", si, None)
        for ti, tg in enumerate(ed["targets"]):
            tx, ty = mover_xy(tg)
            if math.hypot(gx - tx, gy - ty) <= dock_r(tg) + 4:
                return ("target", ti, None)
        for i, cr in enumerate(ed["cores"]):
            cx, cy = mover_xy(cr)
            if math.hypot(gx - cx, gy - cy) <= max(14, core_r(cr)):
                return ("core", i, None)
        for i, fu in enumerate(ed["fuel"]):
            fx, fy = mover_xy(fu)
            if math.hypot(gx - fx, gy - fy) <= max(14, fuel_r(fu)):
                return ("fuel", i, None)
        for i, w in enumerate(ed["wormholes"]):
            ax, ay, bx, by = _wormhole_base(w)
            if math.hypot(gx - ax, gy - ay) <= max(20, wormhole_r(w) + 3):
                return ("wormhole", i, "a")
            if math.hypot(gx - bx, gy - by) <= max(20, wormhole_r(w) + 3):
                return ("wormhole", i, "b")
        for i, b in enumerate(ed["barriers"]):
            if point_in_polygon(gx, gy, _barrier_poly(b)):
                return ("barrier", i, None)
        return None

    def _ed_marquee_pick(self, x0, y0, x1, y1):
        """Every editor item inside the box (x0, y0)-(x1, y1) as
        [(kind, index)], in press order: point items (planets,
        pads, docks, cores, fuel) by their center position, a
        wormhole when either mouth is inside, a barrier when any
        polygon point is inside."""
        ed = self.editor
        out = []

        def inside(x, y):
            return x0 <= x <= x1 and y0 <= y <= y1

        for i, p in enumerate(ed["planets"]):
            if inside(p["x"], p["y"]):
                out.append(("planet", i))
        for key, lst in (("start", ed["starts"]),
                         ("target", ed["targets"])):
            for i, mv in enumerate(lst):
                mx, my = mover_xy(mv)
                if inside(mx, my):
                    out.append((key, i))
        for key, lst in (("core", ed["cores"]),
                         ("fuel", ed["fuel"])):
            for i, entry in enumerate(lst):
                ex, ey = mover_xy(entry)
                if inside(ex, ey):
                    out.append((key, i))
        for i, w in enumerate(ed["wormholes"]):
            ax, ay, bx, by = _wormhole_base(w)
            if inside(ax, ay) or inside(bx, by):
                out.append(("wormhole", i))
        for i, b in enumerate(ed["barriers"]):
            if any(inside(q[0], q[1]) for q in _barrier_poly(b)):
                out.append(("barrier", i))
        return out

    @staticmethod
    def _ed_offset_mover(mv, dx, dy):
        """Shift a mover dict by (dx, dy): its stored position, its
        orbit center, and its path waypoints all move together, so
        the pasted item rides the same route from its new home."""
        mv["x"] = round(mv["x"] + dx, 1)
        mv["y"] = round(mv["y"] + dy, 1)
        if mv.get("orbit"):
            orb = mv["orbit"]
            orb["cx"] = round(orb["cx"] + dx, 1)
            orb["cy"] = round(orb["cy"] + dy, 1)
        if mv.get("path"):
            mv["path"]["pts"] = [[round(q[0] + dx, 1),
                                  round(q[1] + dy, 1)]
                                 for q in mv["path"]["pts"]]

    @classmethod
    def _ed_shift_item(cls, kind, item, dx, dy):
        """Shift an editor item in place by (dx, dy): every
        coordinate moves together, so a barrier keeps its shape,
        a wormhole pair keeps its spacing, and a mover's stored
        position stays on its orbit / path. Shared by
        _ed_offset_item (which deep-copies first) and
        _ed_clamp_item_to_field (which shifts the pasted item
        into the field)."""
        if kind == "planet":
            item["x"] = round(item["x"] + dx)
            item["y"] = round(item["y"] + dy)
            if item.get("orbit"):
                orb = item["orbit"]
                orb["cx"] = round(orb["cx"] + dx, 1)
                orb["cy"] = round(orb["cy"] + dy, 1)
            if item.get("path"):
                item["path"]["pts"] = [[round(q[0] + dx, 1),
                                        round(q[1] + dy, 1)]
                                       for q in item["path"]["pts"]]
        elif kind in ("start", "target"):
            cls._ed_offset_mover(item, dx, dy)
        elif kind in ("core", "fuel"):
            if isinstance(item, dict):
                cls._ed_offset_mover(item, dx, dy)
            else:
                item[0] = round(item[0] + dx)
                item[1] = round(item[1] + dy)
        elif kind == "wormhole":
            if isinstance(item, dict):
                for mouth in ("a", "b"):
                    cls._ed_offset_mover(item[mouth], dx, dy)
            else:
                item[0] = round(item[0] + dx)
                item[1] = round(item[1] + dy)
                item[2] = round(item[2] + dx)
                item[3] = round(item[3] + dy)
        elif kind == "barrier":
            if isinstance(item, dict):
                item["poly"] = [[round(q[0] + dx, 1),
                                 round(q[1] + dy, 1)]
                                for q in item["poly"]]
                if item.get("orbit"):
                    orb = item["orbit"]
                    orb["cx"] = round(orb["cx"] + dx, 1)
                    orb["cy"] = round(orb["cy"] + dy, 1)
                if item.get("path"):
                    item["path"]["pts"] = [[round(q[0] + dx, 1),
                                            round(q[1] + dy, 1)]
                                           for q in item["path"]["pts"]]
            else:
                item[:] = [[round(q[0] + dx, 1), round(q[1] + dy, 1)]
                           for q in item]

    @classmethod
    def _ed_offset_item(cls, kind, item, dx, dy):
        """A deep copy of an editor item shifted by (dx, dy) for
        pasting. Planets keep shape / mass / pulse and get a fresh
        label from the caller; movers and pickups shift their
        orbit/path with them; wormhole pairs shift both mouths;
        barriers shift the whole polygon and its motion. A pasted
        core is unnumbered - keeping the number would duplicate
        it, and the flight resolver would renumber the later one
        anyway. The shift itself is _ed_shift_item, shared with
        the field clamp."""
        it = copy.deepcopy(item)
        if kind in ("core", "fuel") and isinstance(it, dict):
            it.pop("numbered", None)
        cls._ed_shift_item(kind, it, dx, dy)
        return it

    @classmethod
    def _ed_clamp_item_to_field(cls, kind, item):
        """Shift a pasted item into the 960x600 field with ONE
        translation, so a multi-point item keeps its shape: the
        shift that brings the whole bounding box in-field is
        applied to every coordinate (positions, orbit centres,
        path and polygon points). A per-point clamp would collapse
        a barrier or a path at the edge into a line or a point,
        stretch a wormhole pair, and knock a mover's stored
        position off its orbit. Single-point items are unchanged
        by this - a shift is the same as a clamp for one point.
        Returns False when the item is wider or taller than the
        field and no shift can fit it (the caller refuses the
        paste instead of pasting a collapsed shape). Orbit
        extents are not part of the box - a planet orbit may swing
        off the field, and a wormhole orbit that still leaves the
        field after the shift is refused by _ed_paste_refusal."""
        pts = []

        def add(x, y):
            pts.append((x, y))

        def add_orbit(orb):
            if orb:
                add(orb["cx"], orb["cy"])

        def add_path(pth):
            if pth:
                for q in pth["pts"]:
                    add(q[0], q[1])

        def add_mover(mv):
            if isinstance(mv, dict):
                add(mv["x"], mv["y"])
                add_orbit(mv.get("orbit"))
                add_path(mv.get("path"))

        if kind == "planet":
            add(item["x"], item["y"])
            add_orbit(item.get("orbit"))
            add_path(item.get("path"))
        elif kind in ("start", "target"):
            add_mover(item)
        elif kind in ("core", "fuel"):
            if isinstance(item, dict):
                add_mover(item)
            else:
                add(item[0], item[1])
        elif kind == "wormhole":
            if isinstance(item, dict):
                for mouth in ("a", "b"):
                    add_mover(item[mouth])
            else:
                add(item[0], item[1])
                add(item[2], item[3])
        elif kind == "barrier":
            if isinstance(item, dict):
                for q in item["poly"]:
                    add(q[0], q[1])
                add_orbit(item.get("orbit"))
                add_path(item.get("path"))
            else:
                for q in item:
                    add(q[0], q[1])
        if not pts:
            return True
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        if max(xs) - min(xs) > WIDTH or max(ys) - min(ys) > HEIGHT:
            return False
        dx = 0
        if min(xs) < 0:
            dx = -min(xs)
        elif max(xs) > WIDTH:
            dx = WIDTH - max(xs)
        dy = 0
        if min(ys) < 0:
            dy = -min(ys)
        elif max(ys) > HEIGHT:
            dy = HEIGHT - max(ys)
        if dx or dy:
            cls._ed_shift_item(kind, item, dx, dy)
        return True

    @classmethod
    def _ed_clamp_mover_to_field(cls, mv):
        """Shift one mover (one wormhole mouth) into the 960x600
        field with one translation over its own points only: its
        stored position, its orbit center, and its path waypoints.
        The other mouth is untouched, so the pair may stretch -
        that is the point of dragging one mouth on its own. Same
        single-translation rule as _ed_clamp_item_to_field, so a
        path never collapses at the edge. Returns False when the
        mouth's own span is wider or taller than the field and no
        shift can fit it."""
        pts = [(mv["x"], mv["y"])]
        if mv.get("orbit"):
            pts.append((mv["orbit"]["cx"], mv["orbit"]["cy"]))
        if mv.get("path"):
            pts.extend((q[0], q[1]) for q in mv["path"]["pts"])
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        if max(xs) - min(xs) > WIDTH or max(ys) - min(ys) > HEIGHT:
            return False
        dx = 0
        if min(xs) < 0:
            dx = -min(xs)
        elif max(xs) > WIDTH:
            dx = WIDTH - max(xs)
        dy = 0
        if min(ys) < 0:
            dy = -min(ys)
        elif max(ys) > HEIGHT:
            dy = HEIGHT - max(ys)
        if dx or dy:
            cls._ed_offset_mover(mv, dx, dy)
        return True

    def _ed_paste_refusal(self, kind, it, ed):
        """The paste refusal for an item at its final (clamped)
        spot, or None when the paste is legal: the same placement
        rules the editor tools enforce, so a paste can never create
        an item the tools would refuse to place. Cores and fuel use
        the wormhole gap rule with the tool's own message; pads and
        docks use the planet / barrier rules (the tools refuse
        those spots silently, so paste says why); a barrier over a
        pad or dock is refused the same way the barrier finishes
        refuse it; a wormhole whose orbit would leave the field is
        refused outright, since a code with it is rejected; a
        planet covering a pad or dock, a pad or dock on a wormhole
        mouth, and a wormhole mouth in a core/fuel gap or on a pad
        or dock are refused like the tools refuse them. A core
        inside a planet is placeable by the Core tool too, so
        paste allows it as well."""
        if kind in ("core", "fuel"):
            x, y = _pickup_pos(it, 0.0)
            r = core_r(it) if kind == "core" else fuel_r(it)
            need = _wormhole_pickup_need(x, y, ed["wormholes"], r)
            if need is not None:
                # the tool's own wording: "cores need", "fuel needs"
                who = "cores need" if kind == "core" else "fuel needs"
                return ("Too close to a wormhole mouth - "
                        f"{who} {need:.0f} px of room.")
        elif kind in ("start", "target"):
            what = "start pad" if kind == "start" else "dock"
            x, y = it["x"], it["y"]
            if point_in_barriers(x, y, barriers_at(ed["barriers"], 0.0)):
                return f"A {what} can't sit inside a barrier."
            if _ed_on_planet(ed, x, y):
                return f"A {what} can't sit inside a planet."
            if self._ed_on_wormhole_mouth(ed, x, y):
                return f"A {what} can't sit on a wormhole mouth."
        elif kind == "planet":
            covered = self._ed_planet_covers_pad_dock(ed, it)
            if covered is not None:
                return f"A planet can't cover a {covered}."
        elif kind == "wormhole":
            mouths = (it["a"], it["b"]) if isinstance(it, dict) else ()
            for mv in mouths:
                orb = mv.get("orbit") if isinstance(mv, dict) else None
                if orb is not None and (
                        orb["cx"] - orb["radius"] < 0
                        or orb["cx"] + orb["radius"] > WIDTH
                        or orb["cy"] - orb["radius"] < 0
                        or orb["cy"] + orb["radius"] > HEIGHT):
                    return "A wormhole orbit can't leave the field."
            ax, ay, bx, by = _wormhole_base(it)
            if (ax, ay) == (bx, by):
                return ("The two wormhole mouths can't be at the "
                        "same point.")
            for mx, my in ((ax, ay), (bx, by)):
                refusal = self._ed_mouth_refusal(
                    ed, mx, my, wormhole_r(it))
                if refusal is not None:
                    return refusal
        elif kind == "barrier":
            # the barrier finishes refuse a barrier covering any
            # pad or dock ("a barrier on a pad or dock breaks the
            # level") - paste checks the same t=0 polygon against
            # the pads' and docks' t=0 positions
            poly = it["poly"] if isinstance(it, dict) else it
            for mv in ed["starts"]:
                mx, my = mover_xy(mv)
                if point_in_polygon(mx, my, poly):
                    return "A barrier can't cover a start pad."
            for mv in ed["targets"]:
                mx, my = mover_xy(mv)
                if point_in_polygon(mx, my, poly):
                    return "A barrier can't cover a dock."
        return None

    def _ed_copy(self):
        """Copy every selected item into the editor clipboard (deep
        copies, so later edits to the originals never change them).
        Copy is not an undo step, and it never clears the
        selection."""
        if self.mode != "editor" or self.editor is None:
            return
        sels = self._ed_selections()
        if not sels:
            return
        self._ed_clipboard = [(kind, copy.deepcopy(item))
                              for kind, _idx, item in sels]
        if len(sels) == 1:
            self.message = f"Copied {sels[0][0]}."
        else:
            self.message = f"Copied {len(sels)} items."
        # the Paste button enables on a copy, so redraw the editor
        # buttons right away instead of waiting for the next edit
        self.ed_dirty = True

    @staticmethod
    def _ed_free_barrier_label(ed):
        """The lowest free B-number for a new barrier: B1, B2, ...,
        skipping labels already in use - the same rule pasted
        planets use for P-numbers, so a deleted B2 frees its name
        for the next barrier instead of stacking B25s."""
        used = {b.get("label", "") for b in ed["barriers"]
                if isinstance(b, dict)}
        n = 1
        while f"B{n}" in used:
            n += 1
        return f"B{n}"

    @staticmethod
    def _ed_free_planet_label(ed, prefix):
        """The lowest free planet label for `prefix` ("P" for the
        Planet tool, "S" for the Shape tool): P1, P2, ..., skipping
        labels already in use - the same rule pasted planets and
        new barriers use, so erasing P2 and placing a new planet
        reuses P2 instead of stacking a second P3."""
        used = {str(pl.get("label", "")) for pl in ed["planets"]}
        n = 1
        while f"{prefix}{n}" in used:
            n += 1
        return f"{prefix}{n}"

    @staticmethod
    def _ed_orbit_spec(x, y, gx, gy):
        """The orbit spec for an item at (x, y) orbiting the
        clicked center (gx, gy), radius clamped to [30, 380].
        When the clamp bites (center closer than 30 or farther
        than 380) the center slides along the item-to-center line
        to the clamped distance, so the item's t=0 position stays
        exactly where it was instead of jumping to the clamped
        circle (and jumping back when the orbit is removed)."""
        dist = math.hypot(gx - x, gy - y)
        radius = max(30.0, min(380.0, dist))
        if dist == 0:
            cx, cy = x - radius, y
        elif radius != dist:
            cx = x + (gx - x) / dist * radius
            cy = y + (gy - y) / dist * radius
        else:
            cx, cy = gx, gy
        return {"cx": round(cx, 1) if radius != dist else round(cx),
                "cy": round(cy, 1) if radius != dist else round(cy),
                "radius": round(radius, 1), "speed": 0.25,
                "phase": round(math.atan2(y - cy, x - cx), 4)}

    @staticmethod
    def _ed_mouth_refusal(ed, x, y, wr=WORMHOLE_RADIUS):
        """Why a wormhole mouth of radius `wr` cannot sit at
        (x, y), or None when it can: the mirror of the Core/Fuel
        tools' wormhole-gap rule (a mouth inside a pickup's gap
        makes the pickup uncollectable) and of the pad/dock
        placement rules (a mouth on a pad warps the ship away at
        launch, a mouth on a dock makes docking a warp)."""
        for key, get_r, who in (("cores", core_r, "core"),
                                ("fuel", fuel_r, "fuel canister")):
            for entry in ed[key]:
                ex, ey = _pickup_pos(entry, 0.0)
                req = wr + get_r(entry) + 5
                if math.hypot(x - ex, y - ey) < req:
                    return (f"Too close to a {who} - a wormhole "
                            f"mouth needs {req:.0f} px of room.")
        for key, what in (("starts", "start pad"),
                          ("targets", "dock")):
            for mv in ed[key]:
                mx, my = mover_xy(mv)
                if math.hypot(x - mx, y - my) < wr:
                    return f"A wormhole mouth can't sit on a {what}."
        return None

    @staticmethod
    def _ed_on_wormhole_mouth(ed, x, y):
        """True when (x, y) sits inside a wormhole mouth's warp
        radius - the spot a pad or dock refuses, the mirror of
        _ed_mouth_refusal's pad/dock rule."""
        for w in ed["wormholes"]:
            ax, ay, bx, by = _wormhole_base(w)
            wr = wormhole_r(w)
            if math.hypot(x - ax, y - ay) < wr \
                    or math.hypot(x - bx, y - by) < wr:
                return True
        return False

    @staticmethod
    def _ed_planet_covers_pad_dock(ed, pl):
        """"start pad" / "dock" when planet `pl` covers one (the
        mirror of the pad/dock tools refusing a planet's crash
        radius, and of the planet drag refusing to cover one),
        else None."""
        for key, what in (("starts", "start pad"),
                          ("targets", "dock")):
            for mv in ed[key]:
                mx, my = mover_xy(mv)
                if _ed_planet_covers(pl, mx, my):
                    return what
        return None

    @staticmethod
    def _ed_label_barrier(entry, label):
        """A barrier entry carrying `label`: a dict keeps its shape
        and gains the label, a plain polygon list becomes a dict
        holding the label - the label has nowhere else to live."""
        if isinstance(entry, dict):
            entry["label"] = label
            return entry
        return {"poly": [list(q) for q in entry], "label": label}

    def _ed_paste(self):
        """Paste the clipboard as new items, offset so they do not
        land exactly on the originals, and select them. One undo
        step for the whole paste; at the cap for a kind it refuses
        and pastes nothing. Every item is first shifted into the
        field with one translation (so a barrier or a path keeps
        its shape) and then run through the same placement rules
        the editor tools enforce, so a paste can never create an
        item the tools would refuse (a core in the wormhole gap,
        a pad on a planet, a barrier over a pad, an orbit off the
        field): a refused paste pastes nothing and takes no undo
        step. The pasted items are checked against each other as
        well as the standing level. An item wider or taller than the field is refused
        outright instead of pasted collapsed. The whole paste is
        atomic: if any one item is refused, none of them paste.
        Returns True when items were pasted."""
        if self.mode != "editor" or self.editor is None:
            return False
        clip = self._ed_clipboard
        if not clip:
            return False
        ed = self.editor
        lists = {"planet": ed["planets"], "start": ed["starts"],
                 "target": ed["targets"], "core": ed["cores"],
                 "fuel": ed["fuel"], "wormhole": ed["wormholes"],
                 "barrier": ed["barriers"]}
        caps = {"planet": (24, "planets"), "core": (24, "cores"),
                "fuel": (FUEL_MAX, "fuel canisters"),
                "wormhole": (8, "wormholes"),
                "barrier": (BARRIER_MAX, "barriers"),
                "start": (STARTS_MAX, "start pads"),
                "target": (DOCKS_MAX, "docks")}
        # validate everything first, so a late refusal cannot
        # leave half a paste behind
        counts = {}
        used_planet_labels = {str(p.get("label", ""))
                              for p in ed["planets"]}
        used_barrier_labels = {b.get("label", "")
                               for b in ed["barriers"]
                               if isinstance(b, dict)}
        new_items = []
        for kind, item in clip:
            lst = lists.get(kind)
            if lst is None:
                return False
            cap, what = caps[kind]
            counts[kind] = counts.get(kind, 0) + 1
            if len(lst) + counts[kind] - 1 >= cap:
                self.message = f"At most {cap} {what}."
                return False
            it = self._ed_offset_item(kind, item, self._ED_CLIP_DX,
                                      self._ED_CLIP_DY)
            if not self._ed_clamp_item_to_field(kind, it):
                # wider or taller than the field: no shift can fit
                # it, so refuse rather than pasting a collapsed shape
                self.message = "Too big to fit in the field."
                return False
            if kind == "planet":
                # a pasted planet gets a fresh label, never a
                # duplicate: take the lowest free P-number, so a
                # deleted P2 frees its name for the next paste
                # instead of stacking P25s (labels already handed
                # out in this same paste count as used)
                n = 1
                while f"P{n}" in used_planet_labels:
                    n += 1
                it["label"] = f"P{n}"
                used_planet_labels.add(f"P{n}")
            elif kind == "barrier":
                # a pasted barrier gets a fresh label the same way,
                # never a duplicate: the lowest free B-number
                n = 1
                while f"B{n}" in used_barrier_labels:
                    n += 1
                it = self._ed_label_barrier(it, f"B{n}")
                used_barrier_labels.add(f"B{n}")
            new_items.append((kind, it))
        # placement rules run against the level WITH the whole
        # paste in it, not just the level as it stands: the pasted
        # items must also be legal against each other (a pasted
        # barrier covering a pasted pad, a pasted core in a pasted
        # wormhole's gap, a pasted pad inside a pasted planet).
        # No item is checked against itself - every rule tests a
        # different kind than the item's own.
        merged = dict(ed)
        for key in ("planets", "starts", "targets", "cores", "fuel",
                    "wormholes", "barriers"):
            merged[key] = ed[key] + [it for k2, it in new_items
                                     if lists[k2] is ed[key]]
        for kind, it in new_items:
            refusal = self._ed_paste_refusal(kind, it, merged)
            if refusal is not None:
                self.message = refusal
                return False
        self.ed_push_undo()
        new_sel = []
        for kind, it in new_items:
            lists[kind].append(it)
            new_sel.append((kind, len(lists[kind]) - 1))
        ed["sel"] = new_sel
        prim = self._ed_primary_sel()
        ed["motion_sel"] = (self._ed_motion_sel_for(*prim)
                            if prim is not None else None)
        self.ed_dirty = True
        if len(new_items) == 1:
            self.message = f"Pasted {new_items[0][0]}."
        else:
            self.message = f"Pasted {len(new_items)} items."
        return True

    def _ed_duplicate(self):
        """Copy the selection and paste it in one step: the same
        offset, cap, label and numbering rules as Paste, one undo
        step. Nothing selected: nothing happens."""
        if self.mode != "editor" or self.editor is None:
            return
        sels = self._ed_selections()
        if not sels:
            return
        self._ed_copy()
        if self._ed_paste():
            if len(sels) == 1:
                self.message = f"Duplicated {sels[0][0]}."
            else:
                self.message = f"Duplicated {len(sels)} items."

    def _ed_sync_barrier_orbit_pos(self, b):
        """A moving barrier's stored polygon is its t=0 position, so
        after a wheel radius change the polygon is translated to sit
        on the orbit's t=0 point again (otherwise the wall would
        orbit a circle displaced from its drawn route)."""
        orb = b.get("orbit")
        if not orb:
            return
        cx, cy = barrier_centroid(b["poly"])
        tx = orb["cx"] + math.cos(orb["phase"]) * orb["radius"]
        ty = orb["cy"] + math.sin(orb["phase"]) * orb["radius"]
        dx, dy = tx - cx, ty - cy
        b["poly"] = [[round(q[0] + dx, 1), round(q[1] + dy, 1)]
                     for q in b["poly"]]

    @staticmethod
    def _ed_sync_mover_orbit_pos(mv):
        """A moving pad/dock/wormhole mouth's stored x/y is its
        t=0 position, so after a wheel radius change it is moved
        onto the orbit's t=0 point again (otherwise deleting the
        orbit snaps the pad back to where it was before the
        orbit grew - the wheel updated the orbit but not the
        stored position it falls back to)."""
        orb = mv.get("orbit")
        if not orb:
            return
        mv["x"] = round(orb["cx"] + math.cos(orb["phase"])
                       * orb["radius"])
        mv["y"] = round(orb["cy"] + math.sin(orb["phase"])
                       * orb["radius"])

    def _ed_sync_pickup_orbit_pos(self, entry):
        """A moving core/fuel's stored x/y is its t=0 position, so
        after a wheel radius change it is moved onto the orbit's t=0
        point again (otherwise it would ride a circle displaced from
        its drawn route)."""
        orb = entry.get("orbit")
        if not orb:
            return
        entry["x"] = round(orb["cx"] + math.cos(orb["phase"])
                           * orb["radius"], 1)
        entry["y"] = round(orb["cy"] + math.sin(orb["phase"])
                           * orb["radius"], 1)

    def _ed_wheel_pulse(self, pu, direction, shift=False):
        """One wheel turn on a pulsing object with the Pulse tool:
        Shift changes the cycle length (1..30 s), otherwise the
        on-time (0.5 s .. the whole cycle). Same rule as planets."""
        if shift:
            period = round(max(1.0, min(30.0,
                                        pu["period"] + direction * 0.5)), 1)
            pu["period"] = period
            pu["on"] = round(max(0.5, min(period, pu["on"])), 1)
        else:
            pu["on"] = round(max(0.5, min(pu["period"],
                                          pu["on"] + direction * 0.5)), 1)

    def _ed_resize_planet(self, ed, idx, delta):
        """Resize a planet in place by delta px, clamped to
        [PLANET_R_MIN, PLANET_R_MAX]. A shaped planet scales its
        shape offsets about the center, so the polygon grows with
        the radius; a round planet just gets a new "r"."""
        pl = ed["planets"][idx]
        if pl.get("shape"):
            cur = planet_true_r(pl)
            new = _clamp_r(cur + delta, PLANET_R_MIN, PLANET_R_MAX, cur)
            if new == cur:
                return
            factor = new / cur
            pl["shape"] = [[round(dx * factor, 1),
                            round(dy * factor, 1)]
                           for dx, dy in pl["shape"]]
            pl["r"] = round(new)
        else:
            pl["r"] = _clamp_r(pl["r"] + delta, PLANET_R_MIN,
                               PLANET_R_MAX, pl["r"])

    def _ed_resize_mover(self, mv, delta, lo, hi, default):
        """Resize a pad/dock mover dict in place by delta px,
        clamped to [lo, hi]; "r" is dropped when it returns to
        the default, so a default-size object stays plain."""
        cur = mv.get("r", default) if isinstance(mv, dict) else default
        new = _clamp_r(cur + delta, lo, hi, default)
        if isinstance(mv, dict):
            if new == default:
                mv.pop("r", None)
            else:
                mv["r"] = new

    def _ed_resize_pickup(self, lst, idx, delta, lo, hi, default):
        """Resize a core/fuel entry in place by delta px, clamped
        to [lo, hi]. A plain (x, y) entry becomes a dict first;
        "r" is dropped when it returns to the default."""
        entry = lst[idx]
        if not isinstance(entry, dict):
            entry = {"x": entry[0], "y": entry[1]}
            lst[idx] = entry
        cur = entry.get("r", default)
        new = _clamp_r(cur + delta, lo, hi, default)
        if new == default:
            entry.pop("r", None)
        else:
            entry["r"] = new

    def _ed_resize_wormhole(self, ed, idx, delta):
        """Resize a wormhole pair in place by delta px, clamped to
        the wormhole bounds. A plain 4-tuple becomes a per-mouth
        dict first; "r" is dropped when it returns to the default."""
        w = ed["wormholes"][idx]
        if not isinstance(w, dict):
            ax, ay, bx, by = w
            w = {"a": {"x": ax, "y": ay}, "b": {"x": bx, "y": by}}
            ed["wormholes"][idx] = w
        cur = w.get("r", WORMHOLE_RADIUS)
        new = _clamp_r(cur + delta, WORMHOLE_R_MIN, WORMHOLE_R_MAX,
                       WORMHOLE_RADIUS)
        if new == WORMHOLE_RADIUS:
            w.pop("r", None)
        else:
            w["r"] = new

    def ed_wheel(self, gx, gy, direction, shift=False):
        """One editor wheel turn: same snapshot rule as a press.
        The wheel never commits the boxes (F28): a typed-but-
        uncommitted value is dropped by the syncs below, which
        rewrite the box to the target's true value - the planet
        itself is not resized by the typed value and no undo step
        is pushed. The syncs run right away, like a click does:
        the wheel can reselect a planet without a press, and a
        Save before the next redraw would otherwise commit the
        boxes' stale values for it. The sync respects a box the
        user is typing in - unless its recorded key went stale,
        which is exactly a selection change."""
        if self.editor is None:
            return
        before = self._ed_snapshot()
        self._ed_wheel_inner(gx, gy, direction, shift)
        self._ed_push_if_changed(before)
        self._ed_sync_speed_boxes()
        self._ed_sync_pulse_box()
        self._ed_sync_size_box()
        self._ed_sync_mass_box()
        self._ed_sync_rotate_deg_box()

    def _ed_wheel_resize(self, gx, gy, direction, shift=False):
        """Sel-tool wheel over a pad, dock, core, fuel canister or
        wormhole mouth resizes it (up bigger, down smaller, 2 px a
        turn, Shift = 10 px). Returns True when something resized.
        Runs before the planet hit-test, so a resizable object
        sitting inside a planet still takes the wheel."""
        ed = self.editor
        step = 10 if shift else 2
        for key, lst, lo, hi, default, get_r in (
                ("start", ed["starts"], PAD_R_MIN, PAD_R_MAX,
                 PAD_RADIUS, pad_r),
                ("target", ed["targets"], DOCK_R_MIN, DOCK_R_MAX,
                 DOCK_RADIUS, dock_r)):
            for mi, mv in enumerate(lst):
                mx, my = mover_xy(mv)
                if math.hypot(gx - mx, gy - my) > get_r(mv) + 4:
                    continue
                ed["sel"] = [(key, mi)]
                ed["motion_sel"] = ("mover", (key, mi))
                self._ed_resize_mover(mv, direction * step,
                                      lo, hi, default)
                self.ed_dirty = True
                return True
        for key, lst, lo, hi, default, get_r in (
                ("core", ed["cores"], CORE_R_MIN, CORE_R_MAX,
                 CORE_RADIUS, core_r),
                ("fuel", ed["fuel"], FUEL_R_MIN, FUEL_R_MAX,
                 FUEL_RADIUS, fuel_r)):
            for mi, entry in enumerate(lst):
                ex, ey = _pickup_pos(entry, 0.0)
                if math.hypot(gx - ex, gy - ey) > max(14, get_r(entry)):
                    continue
                ed["sel"] = [(key, mi)]
                ed["motion_sel"] = (key, mi)
                self._ed_resize_pickup(lst, mi, direction * step,
                                       lo, hi, default)
                self.ed_dirty = True
                return True
        for wi, w in enumerate(ed["wormholes"]):
            ax, ay, bx, by = _wormhole_base(w)
            wr = max(20, wormhole_r(w) + 3)
            if math.hypot(gx - ax, gy - ay) > wr \
                    and math.hypot(gx - bx, gy - by) > wr:
                continue
            ed["sel"] = [("wormhole", wi)]
            # the motion target is the mouth under the wheel, so
            # the speed boxes show that mouth's orbit/path - not
            # always mouth "a"
            mouth = "a" if math.hypot(gx - ax, gy - ay) <= wr else "b"
            ed["motion_sel"] = ("wormhole", (wi, mouth))
            self._ed_resize_wormhole(ed, wi, direction * step)
            self.ed_dirty = True
            return True
        return False

    def _ed_wheel_hover(self, gx, gy):
        """The item under the wheel as (kind, idx), or None, in
        the wheel's own hit order: pads, docks, cores, fuel and
        wormhole mouths before planets (a resizable object inside
        a planet still takes the wheel), barriers last."""
        ed = self.editor
        for key, lst, get_r in (("start", ed["starts"], pad_r),
                                ("target", ed["targets"], dock_r)):
            for mi, mv in enumerate(lst):
                mx, my = mover_xy(mv)
                if math.hypot(gx - mx, gy - my) <= get_r(mv) + 4:
                    return (key, mi)
        for key, lst, get_r in (("core", ed["cores"], core_r),
                                ("fuel", ed["fuel"], fuel_r)):
            for mi, entry in enumerate(lst):
                ex, ey = _pickup_pos(entry, 0.0)
                if math.hypot(gx - ex, gy - ey) <= max(14,
                                                       get_r(entry)):
                    return (key, mi)
        for wi, w in enumerate(ed["wormholes"]):
            ax, ay, bx, by = _wormhole_base(w)
            wr = max(20, wormhole_r(w) + 3)
            if math.hypot(gx - ax, gy - ay) <= wr \
                    or math.hypot(gx - bx, gy - by) <= wr:
                return ("wormhole", wi)
        for i, p in enumerate(ed["planets"]):
            if math.hypot(gx - p["x"], gy - p["y"]) <= p["r"] + 6:
                return ("planet", i)
        for i, b in enumerate(ed["barriers"]):
            if point_in_polygon(gx, gy, _barrier_poly(b)):
                return ("barrier", i)
        return None

    def _ed_wheel_resize_selection(self, gx, gy, direction,
                                   shift=False):
        """Sel-tool wheel over one of several selected items:
        resize every selected resizable item by the same delta
        (2 px a turn, Shift = 10 px), each clamped to its own
        kind bounds, keeping the whole selection. Returns True
        when it handled the wheel. A single selection, a hover
        outside the selection, or a selection with nothing
        resizable falls through to the old single-item wheel."""
        ed = self.editor
        sel = ed.get("sel") or []
        if len(sel) <= 1:
            return False
        hover = self._ed_wheel_hover(gx, gy)
        if hover is None or hover not in sel:
            return False
        targets = self._ed_size_targets()
        if not targets:
            return False
        delta = direction * (10 if shift else 2)
        for tgt in targets:
            if tgt[0] == "planet" and delta > 0:
                # wheel-growing a planet over a pad/dock is
                # refused for that planet (the others still
                # resize), the mirror of the planet drag rule
                sim = copy.deepcopy(ed["planets"][tgt[1]])
                self._ed_resize_planet({"planets": [sim]}, 0, delta)
                if self._ed_planet_covers_pad_dock(ed, sim) \
                        is not None:
                    continue
            self._ed_size_set(tgt, self._ed_size_get(tgt) + delta)
        self.ed_dirty = True
        return True

    def _ed_wheel_inner(self, gx, gy, direction, shift=False):
        ed = self.editor
        if ed is None:
            return
        if self.ed_tool.get() == "rotate":
            # the wheel over a shaped planet or barrier rotates it:
            # up by the Rotate deg box, down the same, Shift reverses
            deg = -float(self._rotate_deg()) if shift \
                else float(self._rotate_deg())
            if direction < 0:
                deg = -deg
            self._ed_rotate_at(gx, gy, deg)
            return
        if self.ed_tool.get() == "select":
            # wheel over one of several selected items resizes
            # every selected resizable item by the same delta,
            # keeping the selection (one undo step via ed_wheel)
            if self._ed_wheel_resize_selection(gx, gy, direction,
                                               shift):
                return
            # a resizable object under the wheel takes it first, even
            # when it sits inside a planet: the planet hit-test below
            # used to swallow the wheel (and the resize block was
            # guarded by `target is None`), so a core on a planet's
            # disc could never be resized
            if self._ed_wheel_resize(gx, gy, direction, shift):
                return
        target = None
        for i, p in enumerate(ed["planets"]):
            if math.hypot(gx - p["x"], gy - p["y"]) <= p["r"] + 6:
                target = p
                ed["sel"] = [("planet", i)]
                ed["motion_sel"] = ("planet", i)
                break
        if target is None:
            # no planet under the wheel: the pad, dock, core, fuel
            # and wormhole resize already ran above (Sel tool), so
            # what is left here is the orbit/path/pulse wheel for
            # movers and barriers
            tool = self.ed_tool.get()
            # the pad and the dock take the wheel for their own
            # orbit/path
            for key, lst, rad in (("start", ed["starts"], 16),
                                  ("target", ed["targets"],
                                   DOCK_RADIUS + 4)):
                for mi, mv in enumerate(lst):
                    mx, my = mover_xy(mv)
                    if math.hypot(gx - mx, gy - my) > rad:
                        continue
                    if not ((tool == "path" and "path" in mv)
                            or (tool == "orbit" and "orbit" in mv)
                            or (tool == "pulse" and "pulse" in mv)):
                        continue   # wheel does nothing here: the
                        # motion target must not retarget either
                    ed["motion_sel"] = ("mover", (key, mi))
                    if tool == "path" and "path" in mv:
                        pth = mv["path"]
                        pth["speed"] = round(max(5.0, min(300.0,
                                                           pth["speed"]
                                                           + direction * 5)),
                                             1)
                        self.ed_dirty = True
                        return
                    if tool == "orbit" and "orbit" in mv:
                        orb = mv["orbit"]
                        if shift:
                            speed = orb["speed"] + direction * 0.05
                            speed = max(-1.5, min(1.5, speed))
                            if abs(speed) < 0.025:
                                speed = 0.05 if direction > 0 else -0.05
                            orb["speed"] = round(speed, 2)
                        else:
                            orb["radius"] = round(max(30.0, min(380.0,
                                                                 orb["radius"]
                                                                 + direction
                                                                 * 5)), 1)
                            self._ed_sync_mover_orbit_pos(mv)
                        self.ed_dirty = True
                        return
                    if tool == "pulse" and "pulse" in mv:
                        self._ed_wheel_pulse(mv["pulse"], direction,
                                             shift)
                        self.ed_dirty = True
                        return
            # no planet or mover under the wheel: a moving barrier
            # takes it for its own orbit/path speed
            tool = self.ed_tool.get()
            for i, b in enumerate(ed["barriers"]):
                if not isinstance(b, dict):
                    continue
                if not point_in_polygon(gx, gy, b["poly"]):
                    continue
                if not ((tool == "path" and "path" in b)
                        or (tool == "orbit" and "orbit" in b)
                        or (tool == "pulse" and "pulse" in b)):
                    continue
                ed["motion_sel"] = ("barrier", i)
                if tool == "path" and "path" in b:
                    pth = b["path"]
                    pth["speed"] = round(max(5.0, min(300.0,
                                                       pth["speed"]
                                                       + direction * 5)),
                                         1)
                    self.ed_dirty = True
                    return
                if tool == "orbit" and "orbit" in b:
                    orb = b["orbit"]
                    if shift:
                        speed = orb["speed"] + direction * 0.05
                        speed = max(-1.5, min(1.5, speed))
                        if abs(speed) < 0.025:
                            speed = 0.05 if direction > 0 else -0.05
                        orb["speed"] = round(speed, 2)
                    else:
                        orb["radius"] = round(max(30.0, min(380.0,
                                                             orb["radius"]
                                                             + direction
                                                             * 5)), 1)
                        self._ed_sync_barrier_orbit_pos(b)
                    self.ed_dirty = True
                    return
                if tool == "pulse" and "pulse" in b:
                    self._ed_wheel_pulse(b["pulse"], direction, shift)
                    self.ed_dirty = True
                    return
            # a moving core or fuel canister takes the wheel too
            for key, entries in (("core", ed["cores"]),
                                 ("fuel", ed["fuel"])):
                for i, entry in enumerate(entries):
                    if not isinstance(entry, dict):
                        continue
                    ex, ey = _pickup_pos(entry, 0.0)
                    if math.hypot(gx - ex, gy - ey) > 14:
                        continue
                    if not ((tool == "path" and "path" in entry)
                            or (tool == "orbit" and "orbit" in entry)
                            or (tool == "pulse"
                                and "pulse" in entry)):
                        continue
                    ed["motion_sel"] = (key, i)
                    if tool == "path" and "path" in entry:
                        pth = entry["path"]
                        pth["speed"] = round(max(5.0, min(300.0,
                                                           pth["speed"]
                                                           + direction * 5)),
                                             1)
                        self.ed_dirty = True
                        return
                    if tool == "orbit" and "orbit" in entry:
                        orb = entry["orbit"]
                        if shift:
                            speed = orb["speed"] + direction * 0.05
                            speed = max(-1.5, min(1.5, speed))
                            if abs(speed) < 0.025:
                                speed = 0.05 if direction > 0 else -0.05
                            orb["speed"] = round(speed, 2)
                        else:
                            orb["radius"] = round(max(30.0, min(380.0,
                                                                 orb["radius"]
                                                                 + direction
                                                                 * 5)), 1)
                            self._ed_sync_pickup_orbit_pos(entry)
                        self.ed_dirty = True
                        return
                    if tool == "pulse" and "pulse" in entry:
                        self._ed_wheel_pulse(entry["pulse"], direction,
                                             shift)
                        self.ed_dirty = True
                        return
            # a moving wormhole mouth takes the wheel too - over
            # either mouth
            for i, w in enumerate(ed["wormholes"]):
                if not isinstance(w, dict):
                    continue
                ax, ay, bx, by = _wormhole_base(w)
                mouth = None
                if math.hypot(gx - ax, gy - ay) <= 20:
                    mouth = "a"
                elif math.hypot(gx - bx, gy - by) <= 20:
                    mouth = "b"
                if mouth is None:
                    continue
                mv = w.get(mouth)
                if not isinstance(mv, dict):
                    continue
                if not ((tool == "path" and "path" in mv)
                        or (tool == "orbit" and "orbit" in mv)
                        or (tool == "pulse" and "pulse" in mv)):
                    continue
                ed["motion_sel"] = ("wormhole", (i, mouth))
                if tool == "path" and "path" in mv:
                    pth = mv["path"]
                    pth["speed"] = round(max(5.0, min(300.0,
                                                       pth["speed"]
                                                       + direction * 5)),
                                         1)
                    self.ed_dirty = True
                    return
                if tool == "orbit" and "orbit" in mv:
                    orb = mv["orbit"]
                    if shift:
                        speed = orb["speed"] + direction * 0.05
                        speed = max(-1.5, min(1.5, speed))
                        if abs(speed) < 0.025:
                            speed = 0.05 if direction > 0 else -0.05
                        orb["speed"] = round(speed, 2)
                    else:
                        # a mouth's orbit may not leave the field
                        # (the Orbit tool refuses such a center);
                        # other kinds' orbits may swing off the
                        # field by design, so only the mouth
                        # clamps its radius to the field here
                        hi = max(30.0, min(380.0, orb["cx"],
                                           WIDTH - orb["cx"],
                                           orb["cy"],
                                           HEIGHT - orb["cy"]))
                        orb["radius"] = round(max(30.0, min(
                            hi, orb["radius"] + direction * 5)), 1)
                        self._ed_sync_mover_orbit_pos(mv)
                    self.ed_dirty = True
                    return
                if tool == "pulse" and "pulse" in mv:
                    self._ed_wheel_pulse(mv["pulse"], direction, shift)
                    self.ed_dirty = True
                    return
            return
        if self.ed_tool.get() == "path" and "path" in target:
            pth = target["path"]
            pth["speed"] = round(max(5.0, min(300.0,
                                               pth["speed"]
                                               + direction * 5)), 1)
            self.ed_dirty = True
            return
        if self.ed_tool.get() == "orbit" and "orbit" in target:
            orb = target["orbit"]
            if shift:
                speed = orb["speed"] + direction * 0.05
                speed = max(-1.5, min(1.5, speed))
                if abs(speed) < 0.025:
                    speed = 0.05 if direction > 0 else -0.05
                orb["speed"] = round(speed, 2)
            else:
                orb["radius"] = round(max(30.0, min(380.0,
                                                     orb["radius"]
                                                     + direction * 5)), 1)
                self._ed_sync_orbit_pos(target)
            self.ed_dirty = True
            return
        if self.ed_tool.get() == "pulse" and "pulse" in target:
            pu = target["pulse"]
            if shift:
                # cycle length, 1..30 s; the on-time clamps to it
                period = round(max(1.0, min(30.0,
                                            pu["period"] + direction * 0.5)),
                               1)
                pu["period"] = period
                pu["on"] = round(max(0.5, min(period, pu["on"])), 1)
            else:
                # on-time, 0.5 s .. the whole cycle
                pu["on"] = round(max(0.5, min(pu["period"],
                                              pu["on"] + direction * 0.5)),
                                 1)
            self.ed_dirty = True
            return
        if target.get("shape"):
            # the wheel scales a custom shape about its center,
            # clamped to [PLANET_R_MIN, PLANET_R_MAX] like a round
            # planet: a shape at r=95 wheel-up lands on 100 instead
            # of refusing the whole x1.1 step and sticking at 95
            cur = max(math.hypot(dx, dy) for dx, dy in target["shape"])
            factor = 1.1 if direction > 0 else 1.0 / 1.1
            new_r = max(PLANET_R_MIN, min(PLANET_R_MAX, cur * factor))
            factor = new_r / cur
            scaled = [[round(dx * factor, 1), round(dy * factor, 1)]
                      for (dx, dy) in target["shape"]]
            cand = dict(target, shape=scaled)
            covered = self._ed_planet_covers_pad_dock(ed, cand) \
                if new_r > cur else None
            if covered is not None:
                self.message = f"A planet can't cover a {covered}."
            else:
                target["shape"] = scaled
                target["r"] = round(max(
                    math.hypot(dx, dy) for dx, dy in scaled))
            self.ed_dirty = True
            return
        new_r = max(PLANET_R_MIN, min(PLANET_R_MAX,
                                      target["r"] + direction * 2))
        covered = self._ed_planet_covers_pad_dock(
            ed, dict(target, r=new_r)) if new_r > target["r"] else None
        if covered is not None:
            # wheel-growing over a pad/dock is refused, the mirror
            # of the planet drag rule
            self.message = f"A planet can't cover a {covered}."
        else:
            target["r"] = new_r
        self.ed_dirty = True

    def draw_editor(self):
        ed = self.editor
        if ed is None:
            return
        sel_renameable = len(ed["sel"]) == 1 \
            and ((ed["sel"][0][0] == "planet"
                  and ed["sel"][0][1] < len(ed["planets"]))
                 or (ed["sel"][0][0] == "barrier"
                     and ed["sel"][0][1] < len(ed["barriers"])))
        self.ed_rename_btn.config(
            state="normal" if sel_renameable else "disabled")
        self.ed_undo_btn.config(
            state="normal" if self._ed_undo else "disabled")
        self.ed_redo_btn.config(
            state="normal" if self._ed_redo else "disabled")
        # Copy / Duplicate need a selection, Paste needs a copy:
        # without this they would stay enabled with nothing to act
        # on (the buttons are created enabled by default).
        has_sel = self._ed_selected() is not None
        self.ed_copy_btn.config(
            state="normal" if has_sel else "disabled")
        self.ed_duplicate_btn.config(
            state="normal" if has_sel else "disabled")
        self.ed_paste_btn.config(
            state="normal" if self._ed_clipboard is not None
            else "disabled")
        # the Save button shows the price when it creates a new
        # level; editing a saved custom in place is free
        is_new = ed.get("custom_idx") is None
        save_txt = (f"Save (-{CREATE_LEVEL_COST} orbytes)"
                    if is_new else "Save")
        if self.ed_save_btn.cget("text") != save_txt:
            self.ed_save_btn.config(text=save_txt)
        self._ed_sync_speed_boxes()
        self._ed_sync_pulse_box()
        self._ed_sync_size_box()
        self._ed_sync_mass_box()
        self._ed_sync_rotate_deg_box()
        self._ed_sync_core_numbered_box()
        c = self.canvas
        X = self.X
        # wall-clock time for the pulse blink: the editor has no
        # animation clock, it redraws on every interaction, so the
        # live blink comes from time.time() (inline
        # (now + phase) % period < on at each pulsing object)
        now = time.time()
        c.delete("all")
        for (sx, sy, sr, col) in self.stars_far:
            c.create_oval(X(sx - sr), X(sy - sr), X(sx + sr), X(sy + sr),
                          fill=col, outline="")
        for wi, w in enumerate(ed["wormholes"]):
            ax, ay, bx, by = _wormhole_base(w)
            wr = wormhole_r(w) + 3
            for mouth, (wx, wy) in (("a", (ax, ay)), ("b", (bx, by))):
                warp = COLORS["warp"]
                mv = w.get(mouth) if isinstance(w, dict) else None
                if isinstance(mv, dict) and mv.get("pulse"):
                    pu = mv["pulse"]
                    if (now + pu.get("phase", 0.0)) \
                            % pu.get("period", 4.0) >= pu.get("on", 2.0):
                        warp = _blend(warp, "#0b1020", 0.65)
                c.create_oval(X(wx - wr), X(wy - wr), X(wx + wr),
                              X(wy + wr), outline=warp, width=2)
                c.create_oval(X(wx - 4), X(wy - 4), X(wx + 4), X(wy + 4),
                              fill=warp, outline="")
                if ed.get("orbit_wormhole") == (wi, mouth) \
                        or ed.get("path_wormhole") == (wi, mouth):
                    c.create_oval(X(wx - 30), X(wy - 30), X(wx + 30),
                                  X(wy + 30), outline=COLORS["danger"],
                                  width=2, dash=(3, 3))
            if isinstance(w, dict):
                for mouth, mv in (("a", w.get("a")), ("b", w.get("b"))):
                    if not isinstance(mv, dict):
                        continue
                    mx, my = (ax, ay) if mouth == "a" else (bx, by)
                    if mv.get("orbit"):
                        orb = mv["orbit"]
                        c.create_oval(X(orb["cx"] - orb["radius"]),
                                      X(orb["cy"] - orb["radius"]),
                                      X(orb["cx"] + orb["radius"]),
                                      X(orb["cy"] + orb["radius"]),
                                      outline=COLORS["dim"], width=1,
                                      dash=(4, 4))
                        c.create_oval(X(orb["cx"] - 3), X(orb["cy"] - 3),
                                      X(orb["cx"] + 3), X(orb["cy"] + 3),
                                      outline=COLORS["dim"], width=1)
                        c.create_line(X(orb["cx"]), X(orb["cy"]),
                                      X(mx), X(my), fill=COLORS["dim"],
                                      dash=(2, 3))
                    if mv.get("path"):
                        pth = mv["path"]
                        if len(pth["pts"]) >= 2:
                            route = pth["pts"] + [pth["pts"][0]] \
                                if pth.get("loop") else pth["pts"]
                            c.create_line(*[X(v) for q in route for v in q],
                                          fill=COLORS["dim"], width=1,
                                          dash=(4, 4))
                        for (qx, qy) in pth["pts"]:
                            c.create_oval(X(qx - 3), X(qy - 3), X(qx + 3),
                                          X(qy + 3), outline=COLORS["dim"],
                                          width=1)
                    # each moving / pulsing mouth gets its own label
                    parts = _ed_motion_parts(mv)
                    if parts:
                        c.create_text(X(mx), X(my + 34),
                                      text=" - ".join(parts),
                                      fill=COLORS["dim"],
                                      font=("Consolas", self.FS(9)))
        for i, b in enumerate(ed["barriers"]):
            pts = _barrier_poly(b)
            fill = BARRIER_FILL
            if isinstance(b, dict) and b.get("pulse"):
                pu = b["pulse"]
                if (now + pu.get("phase", 0.0)) % pu.get("period", 4.0) \
                        >= pu.get("on", 2.0):
                    fill = _blend(fill, "#0b1020", 0.65)
            c.create_polygon(*[X(v) for q in pts for v in q],
                             fill=fill, outline="")
            lab = b.get("label") if isinstance(b, dict) else ""
            if lab:
                bcx, bcy = barrier_centroid(pts)
                c.create_text(X(bcx), X(bcy), text=lab,
                              fill=COLORS["dim"],
                              font=("Consolas", self.FS(9)))
            if isinstance(b, dict):
                if b.get("orbit"):
                    orb = b["orbit"]
                    c.create_oval(X(orb["cx"] - orb["radius"]),
                                  X(orb["cy"] - orb["radius"]),
                                  X(orb["cx"] + orb["radius"]),
                                  X(orb["cy"] + orb["radius"]),
                                  outline=COLORS["dim"], width=1,
                                  dash=(4, 4))
                    c.create_oval(X(orb["cx"] - 3), X(orb["cy"] - 3),
                                  X(orb["cx"] + 3), X(orb["cy"] + 3),
                                  outline=COLORS["dim"], width=1)
                    bcx, bcy = barrier_centroid(pts)
                    c.create_line(X(orb["cx"]), X(orb["cy"]),
                                  X(bcx), X(bcy), fill=COLORS["dim"],
                                  dash=(2, 3))
                if b.get("path"):
                    pth = b["path"]
                    if len(pth["pts"]) >= 2:
                        route = pth["pts"] + [pth["pts"][0]] \
                            if pth.get("loop") else pth["pts"]
                        c.create_line(*[X(v) for q in route for v in q],
                                      fill=COLORS["dim"], width=1,
                                      dash=(4, 4))
                    for (qx, qy) in pth["pts"]:
                        c.create_oval(X(qx - 3), X(qy - 3), X(qx + 3),
                                      X(qy + 3), outline=COLORS["dim"],
                                      width=1)
                if b.get("pulse"):
                    pu = b["pulse"]
                    c.create_text(X(barrier_centroid(pts)[0]),
                                  X(max(q[1] for q in pts) + 14),
                                  text=(f'PULSE {pu["period"]:g}/'
                                        f'{pu["on"]:g}s'),
                                  fill=COLORS["dim"],
                                  font=("Consolas", self.FS(9)))
            # the armed outline is not motion: a plain polygon being
            # armed for an orbit or a path gets it too
            if ed.get("orbit_barrier") == i \
                    or ed.get("path_barrier") == i:
                xs = [q[0] for q in pts]
                ys = [q[1] for q in pts]
                c.create_rectangle(X(min(xs) - 10), X(min(ys) - 10),
                                   X(max(xs) + 10), X(max(ys) + 10),
                                   outline=COLORS["danger"], width=2,
                                   dash=(3, 3))
        # in-progress barrier rectangle / polygon (dashed, red for a
        # wall, orange for the cutter)
        for rkey, ckey, pkey, col in (
                ("barrier_rect", "barrier_cur", "barrier_poly",
                 COLORS["danger"]),
                ("delbarrier_rect", "delbarrier_cur", "delbarrier_poly",
                 "#ff9a3c")):
            if ed[rkey] is not None and ed[ckey] is not None:
                x0, y0 = ed[rkey]
                x1, y1 = ed[ckey]
                c.create_rectangle(X(min(x0, x1)), X(min(y0, y1)),
                                   X(max(x0, x1)), X(max(y0, y1)),
                                   outline=col, width=2, dash=(4, 3))
            poly = ed[pkey]
            if poly:
                if len(poly) >= 2:
                    c.create_line(*[X(v) for q in poly for v in q],
                                  fill=col, width=2, dash=(4, 3))
                for (qx, qy) in poly:
                    c.create_oval(X(qx - 3), X(qy - 3), X(qx + 3),
                                  X(qy + 3), outline=col, width=1)
        # the marquee rubber-band box while a Sel box-select drag
        # is in progress (dashed, same outline as the rings)
        if ed.get("marquee") is not None:
            x0, y0, x1, y1 = ed["marquee"]
            c.create_rectangle(X(min(x0, x1)), X(min(y0, y1)),
                               X(max(x0, x1)), X(max(y0, y1)),
                               outline=COLORS["probe"], width=1,
                               dash=(4, 3))
        if ed["worm_next"]:
            wx, wy = ed["worm_next"]
            c.create_oval(X(wx - 20), X(wy - 20), X(wx + 20), X(wy + 20),
                          outline=COLORS["danger"], width=2)
        # in-progress custom shape (green, dashed)
        poly = ed["shape_poly"]
        if poly:
            if len(poly) >= 2:
                c.create_line(*[X(v) for q in poly for v in q],
                              fill="#4ade80", width=2, dash=(4, 3))
            for (qx, qy) in poly:
                c.create_oval(X(qx - 3), X(qy - 3), X(qx + 3),
                              X(qy + 3), outline="#4ade80", width=1)
        # the pad and the dock move too: draw their orbit circles and
        # patrol routes, and ring the armed one
        for key, lst, rad in (("start", ed["starts"], 16),
                              ("target", ed["targets"], DOCK_RADIUS)):
            for mi, mv in enumerate(lst):
                mx, my = mover_xy(mv)
                if mv.get("orbit"):
                    orb = mv["orbit"]
                    c.create_oval(X(orb["cx"] - orb["radius"]),
                                  X(orb["cy"] - orb["radius"]),
                                  X(orb["cx"] + orb["radius"]),
                                  X(orb["cy"] + orb["radius"]),
                                  outline=COLORS["dim"], width=1, dash=(4, 4))
                    c.create_oval(X(orb["cx"] - 3), X(orb["cy"] - 3),
                                  X(orb["cx"] + 3), X(orb["cy"] + 3),
                                  outline=COLORS["dim"], width=1)
                    c.create_line(X(orb["cx"]), X(orb["cy"]), X(mx), X(my),
                                  fill=COLORS["dim"], dash=(2, 3))
                if mv.get("path"):
                    pts = mv["path"]["pts"]
                    if len(pts) >= 2:
                        route = pts + [pts[0]] if mv["path"].get("loop") \
                            else pts
                        c.create_line(*[X(v) for q in route for v in q],
                                      fill=COLORS["dim"], width=1, dash=(4, 4))
                    for (qx, qy) in pts:
                        c.create_oval(X(qx - 3), X(qy - 3), X(qx + 3),
                                      X(qy + 3), outline=COLORS["dim"], width=1)
                if ed.get("orbit_mover") == (key, mi) \
                        or ed.get("path_mover") == (key, mi):
                    c.create_oval(X(mx - rad - 10), X(my - rad - 10),
                                  X(mx + rad + 10), X(my + rad + 10),
                                  outline=COLORS["danger"], width=2,
                                  dash=(3, 3))
        for i, p in enumerate(ed["planets"]):
            orb = p.get("orbit")
            if orb:
                cx, cy, orad = orb["cx"], orb["cy"], orb["radius"]
                c.create_oval(X(cx - orad), X(cy - orad), X(cx + orad),
                              X(cy + orad), outline=COLORS["dim"],
                              width=1, dash=(4, 4))
                c.create_oval(X(cx - 3), X(cy - 3), X(cx + 3), X(cy + 3),
                              outline=COLORS["dim"], width=1)
                c.create_line(X(cx), X(cy), X(p["x"]), X(p["y"]),
                              fill=COLORS["dim"], dash=(2, 3))
            if ed.get("orbit_next") == i:
                r0 = p["r"]
                c.create_oval(X(p["x"] - r0 - 10), X(p["y"] - r0 - 10),
                              X(p["x"] + r0 + 10), X(p["y"] + r0 + 10),
                              outline=COLORS["danger"], width=2,
                              dash=(3, 3))
            if p.get("path"):
                pts = p["path"]["pts"]
                if len(pts) >= 2:
                    route = pts + [pts[0]] if p["path"].get("loop") else pts
                    flat = [X(v) for q in route for v in q]
                    c.create_line(*flat, fill=COLORS["dim"], width=1,
                                  dash=(4, 4))
                for (qx, qy) in pts:
                    c.create_oval(X(qx - 3), X(qy - 3), X(qx + 3),
                                  X(qy + 3), outline=COLORS["dim"],
                                  width=1)
            if ed.get("path_next") == i:
                r0 = p["r"]
                c.create_oval(X(p["x"] - r0 - 10), X(p["y"] - r0 - 10),
                              X(p["x"] + r0 + 10), X(p["y"] + r0 + 10),
                              outline=COLORS["danger"], width=2,
                              dash=(3, 3))
        for i, p in enumerate(ed["planets"]):
            r = p["r"]
            if ("planet", i) in ed["sel"]:
                c.create_oval(X(p["x"] - r - 6), X(p["y"] - r - 6),
                              X(p["x"] + r + 6), X(p["y"] + r + 6),
                              outline=COLORS["probe"], width=1, dash=(3, 3))
            if p.get("shape"):
                pts = shape_abs_points(p["x"], p["y"], p["shape"])
                c.create_polygon(*[X(v) for q in pts for v in q],
                                 fill=p["color"],
                                 outline="#ffd9a8" if p.get("repel")
                                 else "#cdd8ff", width=1)
                if p.get("repel"):
                    well_pts = _scaled_poly(pts, p["x"], p["y"], 1.7)
                    c.create_polygon(*[X(v) for q in well_pts for v in q],
                                     outline="#ff9a3c", width=2, dash=(4, 3),
                                     fill="")
            else:
                c.create_oval(X(p["x"] - r), X(p["y"] - r), X(p["x"] + r),
                              X(p["y"] + r), fill=p["color"],
                              outline="#ffd9a8" if p.get("repel") else "#cdd8ff",
                              width=1)
                if p.get("repel"):
                    c.create_oval(X(p["x"] - r * 1.7), X(p["y"] - r * 1.7),
                                  X(p["x"] + r * 1.7), X(p["y"] + r * 1.7),
                                  outline="#ff9a3c", width=2, dash=(4, 3))
            label = f'{p["label"]} r{r}'
            if p.get("shape"):
                label += " - SHAPE"
            if p.get("repel"):
                label += " - REPEL"
            if p.get("path"):
                label += (f' - path {len(p["path"]["pts"])}pts'
                          f' speed {p["path"]["speed"]:.0f}')
                if p["path"].get("loop"):
                    label += " LOOP"
            if p.get("orbit"):
                label += (f' - orbit {p["orbit"]["radius"]:.0f}'
                          f' speed {p["orbit"]["speed"]:+.2f}')
            if p.get("pulse"):
                label += (f' - PULSE {p["pulse"]["period"]:g}/'
                          f'{p["pulse"]["on"]:g}s')
            c.create_text(X(p["x"]), X(p["y"] + r + 14),
                          text=label, fill=COLORS["dim"],
                          font=("Consolas", self.FS(9)))
        for si, st in enumerate(ed["starts"]):
            sx, sy = mover_xy(st)
            pad_col = COLORS["dim"]
            if st.get("pulse"):
                pu = st["pulse"]
                if (now + pu.get("phase", 0.0)) % pu.get("period", 4.0) \
                        >= pu.get("on", 2.0):
                    pad_col = _blend(pad_col, "#0b1020", 0.65)
            pr = pad_r(st)
            c.create_oval(X(sx - pr), X(sy - pr), X(sx + pr), X(sy + pr),
                          outline=pad_col, width=2)
            label = "PAD" if len(ed["starts"]) == 1 else f"PAD {si + 1}"
            parts = _ed_motion_parts(st)
            if parts:
                label += " - " + " - ".join(parts)
            c.create_text(X(sx), X(sy + pr + 12),
                          text=label,
                          fill=COLORS["dim"],
                          font=("Consolas", self.FS(9)))
        for ti, tg in enumerate(ed["targets"]):
            tx, ty = mover_xy(tg)
            dock_col = COLORS["station"]
            if tg.get("pulse"):
                pu = tg["pulse"]
                if (now + pu.get("phase", 0.0)) % pu.get("period", 4.0) \
                        >= pu.get("on", 2.0):
                    dock_col = _blend(dock_col, "#0b1020", 0.65)
            dr = dock_r(tg)
            c.create_oval(X(tx - dr), X(ty - dr),
                          X(tx + dr), X(ty + dr),
                          outline=dock_col, width=3)
            c.create_oval(X(tx - 5), X(ty - 5), X(tx + 5), X(ty + 5),
                          fill=dock_col, outline="")
            label = "DOCK" if len(ed["targets"]) == 1 \
                else f"DOCK {ti + 1}"
            parts = _ed_motion_parts(tg)
            if parts:
                label += " - " + " - ".join(parts)
            c.create_text(X(tx), X(ty + dr + 14),
                          text=label,
                          fill=COLORS["station"],
                          font=("Consolas", self.FS(9)))
        # cores and fuel can move too: draw their orbit circles and
        # patrol routes, and ring the armed one
        for kind, entries, orad in (("core", ed["cores"], 8),
                                    ("fuel", ed["fuel"], 8)):
            for i, entry in enumerate(entries):
                ex, ey = _pickup_pos(entry, 0.0)
                if not isinstance(entry, dict):
                    # a plain pickup has no motion to draw - but it
                    # can still be armed for an orbit or a path
                    if ed.get("orbit_" + kind) == i \
                            or ed.get("path_" + kind) == i:
                        c.create_oval(X(ex - orad - 10), X(ey - orad - 10),
                                      X(ex + orad + 10), X(ey + orad + 10),
                                      outline=COLORS["danger"], width=2,
                                      dash=(3, 3))
                    continue
                if entry.get("orbit"):
                    orb = entry["orbit"]
                    c.create_oval(X(orb["cx"] - orb["radius"]),
                                  X(orb["cy"] - orb["radius"]),
                                  X(orb["cx"] + orb["radius"]),
                                  X(orb["cy"] + orb["radius"]),
                                  outline=COLORS["dim"], width=1,
                                  dash=(4, 4))
                    c.create_oval(X(orb["cx"] - 3), X(orb["cy"] - 3),
                                  X(orb["cx"] + 3), X(orb["cy"] + 3),
                                  outline=COLORS["dim"], width=1)
                    c.create_line(X(orb["cx"]), X(orb["cy"]), X(ex),
                                  X(ey), fill=COLORS["dim"], dash=(2, 3))
                if entry.get("path"):
                    pts = entry["path"]["pts"]
                    if len(pts) >= 2:
                        route = pts + [pts[0]] \
                            if entry["path"].get("loop") else pts
                        c.create_line(*[X(v) for q in route for v in q],
                                      fill=COLORS["dim"], width=1,
                                      dash=(4, 4))
                    for (qx, qy) in pts:
                        c.create_oval(X(qx - 3), X(qy - 3), X(qx + 3),
                                      X(qy + 3), outline=COLORS["dim"],
                                      width=1)
                if ed.get("orbit_" + kind) == i \
                        or ed.get("path_" + kind) == i:
                    c.create_oval(X(ex - orad - 10), X(ey - orad - 10),
                                  X(ex + orad + 10), X(ey + orad + 10),
                                  outline=COLORS["danger"], width=2,
                                  dash=(3, 3))
        nums = _ordered_core_numbers(ed["cores"],
                                     bool(ed.get("core_order", False)))
        for i, entry in enumerate(ed["cores"]):
            cx, cy = _pickup_pos(entry, 0.0)
            core_col = COLORS["core"]
            if isinstance(entry, dict) and entry.get("pulse"):
                pu = entry["pulse"]
                if (now + pu.get("phase", 0.0)) % pu.get("period", 4.0) \
                        >= pu.get("on", 2.0):
                    core_col = _blend(core_col, "#0b1020", 0.65)
            cs = core_r(entry) / CORE_RADIUS
            core_pts = rotate_poly(
                [[cx, cy - 8 * cs], [cx + 6 * cs, cy],
                 [cx, cy + 8 * cs], [cx - 6 * cs, cy]],
                cx, cy, _pickup_rotation(entry))
            c.create_polygon(*[X(v) for pt in core_pts for v in pt],
                             fill=core_col, outline="")
            if i in nums:
                c.create_text(X(cx), X(cy), text=str(nums[i]),
                              fill="#0b1020",
                              font=("Consolas", self.FS(8), "bold"))
            parts = _ed_motion_parts(entry)
            if parts:
                c.create_text(X(cx), X(cy + 22), text=" - ".join(parts),
                              fill=COLORS["dim"],
                              font=("Consolas", self.FS(9)))
        for entry in ed["fuel"]:
            fx, fy = _pickup_pos(entry, 0.0)
            fuel_col = "#ff9a3c"
            if isinstance(entry, dict) and entry.get("pulse"):
                pu = entry["pulse"]
                if (now + pu.get("phase", 0.0)) % pu.get("period", 4.0) \
                        >= pu.get("on", 2.0):
                    fuel_col = _blend(fuel_col, "#0b1020", 0.65)
            fs = fuel_r(entry) / FUEL_RADIUS
            angle = _pickup_rotation(entry)
            ring_pts = rotate_poly(
                [[fx - 8 * fs, fy - 8 * fs], [fx + 8 * fs, fy - 8 * fs],
                 [fx + 8 * fs, fy + 8 * fs], [fx - 8 * fs, fy + 8 * fs]],
                fx, fy, angle)
            dot_pts = rotate_poly(
                [[fx - 3 * fs, fy - 3 * fs], [fx + 3 * fs, fy - 3 * fs],
                 [fx + 3 * fs, fy + 3 * fs], [fx - 3 * fs, fy + 3 * fs]],
                fx, fy, angle)
            c.create_polygon(*[X(v) for pt in ring_pts for v in pt],
                             outline=fuel_col, fill="", width=2)
            c.create_polygon(*[X(v) for pt in dot_pts for v in pt],
                             fill=fuel_col, outline="")
            parts = _ed_motion_parts(entry)
            if parts:
                c.create_text(X(fx), X(fy + 22), text=" - ".join(parts),
                              fill=COLORS["dim"],
                              font=("Consolas", self.FS(9)))
        # a dashed white ring around each selected object (planets
        # get theirs in the planet loop above)
        for kind, sidx in list(ed.get("sel") or []):
                if kind == "start" and sidx < len(ed["starts"]):
                    mx, my = mover_xy(ed["starts"][sidx])
                    sr = pad_r(ed["starts"][sidx]) + 14
                    c.create_oval(X(mx - sr), X(my - sr), X(mx + sr),
                                  X(my + sr), outline=COLORS["probe"],
                                  width=1, dash=(3, 3))
                elif kind == "target" and sidx < len(ed["targets"]):
                    mx, my = mover_xy(ed["targets"][sidx])
                    sr = dock_r(ed["targets"][sidx]) + 6
                    c.create_oval(X(mx - sr),
                                  X(my - sr),
                                  X(mx + sr),
                                  X(my + sr),
                                  outline=COLORS["probe"], width=1,
                                  dash=(3, 3))
                elif kind == "core" and sidx < len(ed["cores"]):
                    cx, cy = _pickup_pos(ed["cores"][sidx], 0.0)
                    sr = max(14, core_r(ed["cores"][sidx]))
                    c.create_oval(X(cx - sr), X(cy - sr), X(cx + sr),
                                  X(cy + sr), outline=COLORS["probe"],
                                  width=1, dash=(3, 3))
                elif kind == "fuel" and sidx < len(ed["fuel"]):
                    fx, fy = _pickup_pos(ed["fuel"][sidx], 0.0)
                    sr = max(14, fuel_r(ed["fuel"][sidx]))
                    c.create_oval(X(fx - sr), X(fy - sr), X(fx + sr),
                                  X(fy + sr), outline=COLORS["probe"],
                                  width=1, dash=(3, 3))
                elif kind == "wormhole" and sidx < len(ed["wormholes"]):
                    ax, ay, bx, by = _wormhole_base(ed["wormholes"][sidx])
                    sr = max(26, wormhole_r(ed["wormholes"][sidx]) + 9)
                    for (wx, wy) in ((ax, ay), (bx, by)):
                        c.create_oval(X(wx - sr), X(wy - sr), X(wx + sr),
                                      X(wy + sr), outline=COLORS["probe"],
                                      width=1, dash=(3, 3))
                elif kind == "barrier" and sidx < len(ed["barriers"]):
                    pts = _barrier_poly(ed["barriers"][sidx])
                    c.create_polygon(*[X(v) for q in pts for v in q],
                                     outline=COLORS["probe"], width=2,
                                     dash=(4, 3), fill="")


# ----------------------------------------------------------------------
# RANDOM MISSION GENERATOR - build by construction: fly a design line
# first and put the station on the path it actually flew, then put
# the cores on a second, differently-arced line that also docks -
# collecting them takes that detour instead of riding the one obvious
# line. A level is handed over only
# once a single launch is verified to dock and collect every core, so
# it is always beatable.
# ----------------------------------------------------------------------
def _dense_flight(specs, start, vx, vy, target, cores=(), seconds=14.0,
                  wormholes=(), barriers=(), core_order=False, t0=0.0,
                  target_pulse=None):
    """Simulate one launch exactly the way the game flies it: planets
    are snapshotted at the flight time of each step (so orbiting and
    patrolling planets move), and wormholes teleport with the game's
    cooldown. Static levels keep the cheap single snapshot. Cores may
    move too (orbit/path entries): they are evaluated at each step's
    clock, starting at t0."""
    x, y = float(start[0]), float(start[1])
    moving = any(sp.get("orbit") or sp.get("path") or sp.get("pulse")
                 for sp in specs)
    moving_b = any(_barrier_moves(b) for b in barriers)
    moving_wh = any(_wormhole_moves(w) for w in wormholes)
    core_specs = [normalize_mover(c) for c in cores]
    # cores that must be collected in order: every core when the
    # level sets core_order, otherwise only the ones marked
    # numbered (by their stored number) - a free core collects
    # any time
    gated = _ordered_core_numbers(cores, core_order)
    planets = planet_snapshot(specs, t0)
    pts = [(x, y)]
    got = [False] * len(cores)
    cd = 0.0
    last_pair = -1
    for step in range(int(seconds / PHYS_DT)):
        t = t0 + (step + 1) * PHYS_DT
        if moving:
            planets = planet_snapshot(specs, t)
        x, y, vx, vy = step_physics(x, y, vx, vy, planets, PHYS_DT)
        cd = max(0.0, cd - PHYS_DT)
        if wormholes:
            wh = wormholes_at(wormholes, t)
            x, y, warped, k = wormhole_step(
                x, y, wh, skip=last_pair if cd > 0.0 else -1,
                entries=wormholes, t=t)
            if warped:
                cd = WORMHOLE_COOLDOWN
                last_pair = k
        pts.append((x, y))
        for j, sp in enumerate(core_specs):
            if got[j] or not pulse_on(sp.get("pulse"), t):
                continue
            if j in gated:
                nxt = next((k for k in gated if not got[k]), None)
                if j != nxt:
                    continue
            cx, cy = mover_at(sp, t)
            if (x - cx) ** 2 + (y - cy) ** 2 <= CORE_RADIUS ** 2:
                got[j] = True
        outcome = check_hit(x, y, planets, target,
                            barriers_at(barriers, t) if barriers else (),
                            dock_pulses=[target_pulse],
                            barrier_pulses=[
                                b.get("pulse") if isinstance(b, dict)
                                else None for b in barriers],
                            t=t)
        if outcome:
            return outcome, pts, got
        if x < -350 or x > WIDTH + 350 or y < -350 or y > HEIGHT + 350:
            # Far outside the field the planets' pull is negligible,
            # so the probe is effectively ballistic and will not come
            # back in time - stop burning steps on a lost flight.
            return "timeout", pts, got
    return "timeout", pts, got


def _near_wormhole(x, y, wormholes, dist=40.0):
    """True when (x, y) sits within dist of any wormhole mouth: the
    warp (17 px) would swallow the ship before it could reach a
    core (19 px) placed there. Moving pairs are checked at their
    stored (t=0) mouths."""
    return any(math.hypot(x - mx, y - my) < dist
               for (ax, ay, bx, by) in wormholes_at(wormholes, 0.0)
               for (mx, my) in ((ax, ay), (bx, by)))


def _wormhole_pickup_need(x, y, wormholes, pickup_r):
    """The clearance a pickup of radius pickup_r needs from a
    wormhole mouth, or None when it is clear: a ship must reach the
    pickup without entering the warp, so the gap must exceed
    wormhole_r + pickup_r + 5 px, per mouth (41 px at the default
    sizes). Moving pairs are checked at their stored (t=0) mouths.
    Returns the largest required gap among the offending mouths,
    for the refusal message. The Random generator does NOT use
    this: it only builds default-size objects, so its fixed 40 px
    fairness rule stays as it is."""
    need = None
    for w, (ax, ay, bx, by) in zip(wormholes,
                                   wormholes_at(wormholes, 0.0)):
        req = wormhole_r(w) + pickup_r + 5
        for mx, my in ((ax, ay), (bx, by)):
            if math.hypot(x - mx, y - my) < req:
                if need is None or req > need:
                    need = req
    return need


def _cores_on_detour(pts_b, planets, start, station, pts_a, fracs,
                     wormholes=()):
    """Place the cores on a second flight path (line B) that also
    docks but arcs differently from the design line A: the cores sit
    on B's route, off A's, so the obvious line leaves them behind and
    collecting them takes the detour. Returns None when the placement
    breaks a fairness rule (inside a planet's crash zone, on the
    start or station, on the straight start->station axis, back on
    line A's route, nearly in a line themselves, or outside the
    field where nobody could see them). A core also may not sit on a
    wormhole mouth: the warp (17 px) would swallow the ship before
    it could reach the core (19 px), so cores stay 40 px clear."""
    cores = []
    total = len(pts_b)
    for frac in fracs:
        cx, cy = pts_b[int(total * frac)]
        cores.append((round(cx), round(cy)))
    ax, ay = station[0] - start[0], station[1] - start[1]
    alen = math.hypot(ax, ay) or 1.0
    for (x, y) in cores:
        if not (34 <= x <= WIDTH - 34 and 34 <= y <= HEIGHT - 34):
            return None
        if any(math.hypot(x - px, y - py) < r + 26
               for (px, py, r) in planets):
            return None
        if math.hypot(x - round(start[0]),
                      y - round(start[1])) < 61:
            return None   # 61, not 60: stored coords are rounded,
                          # and rounding must not shave it under 60
        if math.hypot(x - station[0], y - station[1]) < 47:
            return None
        if _near_wormhole(x, y, wormholes):
            return None
        if abs((x - start[0]) * ay - (y - start[1]) * ax) / alen < 30:
            return None
        if min(math.hypot(x - qx, y - qy) for (qx, qy) in pts_a[::4]) < 26:
            return None
    for a in range(len(cores)):
        for b in range(a + 1, len(cores)):
            if math.hypot(cores[a][0] - cores[b][0],
                          cores[a][1] - cores[b][1]) < 55:
                return None
    if len(cores) >= 3:
        (x1, y1) = cores[0]
        (x2, y2) = cores[len(cores) // 2]
        (x3, y3) = cores[-1]
        if abs(x1 * (y2 - y3) + x2 * (y3 - y1)
               + x3 * (y1 - y2)) / 2 < 900:
            return None
    return cores


def _seg_point_dist(ax, ay, bx, by, px, py):
    """Distance from point P to segment AB."""
    dx, dy = bx - ax, by - ay
    ll = dx * dx + dy * dy
    if ll <= 0:
        return math.hypot(px - ax, py - ay)
    f = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / ll))
    return math.hypot(px - (ax + dx * f), py - (ay + dy * f))


def _add_motion(rng, specs, planets, idx, start):
    """Give one planet of a random level an orbit or a patrol path.
    Returns False (leaving it static) when neither fits cleanly: the
    swept disc / route must stay in the field, off the launch pad,
    and clear of the other planets."""
    sp = specs[idx]
    px, py, r = planets[idx]
    others = [(qx, qy, qr)
              for j, (qx, qy, qr) in enumerate(planets) if j != idx]
    if rng.random() < 0.50:
        max_r = min(px - r - 12, WIDTH - r - 12 - px,
                    py - r - 12, HEIGHT - r - 12 - py,
                    math.hypot(px - start[0], py - start[1]) - r - 70)
        for (qx, qy, qr) in others:
            max_r = min(max_r,
                        math.hypot(px - qx, py - qy) - r - qr - 10)
        if max_r < 42:
            return False
        radius = rng.uniform(42, min(115.0, max_r))
        speed = rng.uniform(0.25, 0.6) * rng.choice([-1, 1])
        phase = rng.uniform(0, math.tau)
        sp["orbit"] = {"cx": round(px), "cy": round(py),
                       "radius": round(radius, 1),
                       "speed": round(speed, 3),
                       "phase": round(phase, 3)}
        sp["x"] = round(px + math.cos(phase) * radius)
        sp["y"] = round(py + math.sin(phase) * radius)
        return True
    pts = [[round(px), round(py)]]
    for _ in range(rng.choice([1, 2, 2, 3])):
        placed = False
        for _try in range(30):
            wx = min(max(px + rng.uniform(-260, 260), 40), WIDTH - 40)
            wy = min(max(py + rng.uniform(-260, 260), 40), HEIGHT - 40)
            lx, ly = pts[-1]
            if math.hypot(wx - lx, wy - ly) < 110:
                continue
            if any(math.hypot(wx - qx, wy - qy) < qr + r + 8
                   for (qx, qy, qr) in others):
                continue
            if any(_seg_point_dist(lx, ly, wx, wy, qx, qy) < qr + r + 6
                   for (qx, qy, qr) in others):
                continue
            if _seg_point_dist(lx, ly, wx, wy,
                               start[0], start[1]) < r + 30:
                continue
            pts.append([round(wx), round(wy)])
            placed = True
            break
        if not placed:
            break
    if len(pts) < 2:
        return False
    path = {"pts": pts, "speed": round(rng.uniform(40, 85), 1),
            "phase": round(rng.random(), 3)}
    if len(pts) >= 3 and rng.random() < 0.3:
        path["loop"] = True
    sp["path"] = path
    return True


def _random_features(rng, specs, planets, start):
    """Roll a random level's twists: repulsors, one moving planet
    (orbit or path), and maybe a wormhole pair. Mutates the specs and
    returns the wormhole list. Most levels stay classic, and anything
    that cannot be placed cleanly is skipped."""
    n_repel = 0
    for sp in specs:
        if n_repel < 2 and rng.random() < 0.15:
            sp["repel"] = True
            n_repel += 1
    if rng.random() < 0.38:
        order = list(range(len(specs)))
        rng.shuffle(order)
        for idx in order:
            if _add_motion(rng, specs, planets, idx, start):
                break
    wormholes = []
    if rng.random() < 0.30:
        for _try in range(40):
            ax, ay = (rng.uniform(60, WIDTH - 60),
                      rng.uniform(60, HEIGHT - 60))
            bx, by = (rng.uniform(60, WIDTH - 60),
                      rng.uniform(60, HEIGHT - 60))
            if math.hypot(bx - ax, by - ay) < 300:
                continue
            ok = True
            for (mx, my) in ((ax, ay), (bx, by)):
                if math.hypot(mx - start[0], my - start[1]) < 90:
                    ok = False
                if any(math.hypot(mx - px, my - py) < r + 34
                       for (px, py, r) in planets):
                    ok = False
            if ok:
                wormholes = [(round(ax), round(ay),
                              round(bx), round(by))]
                break
    return wormholes


def _small_orbit(rng, cx, cy, rmin=15, rmax=35):
    """A small orbit dict for a pickup anchored at (cx, cy): its
    t=0 position is the anchor, and the whole circle stays in the
    field. Returns None when no fitting orbit exists."""
    for _try in range(6):
        radius = rng.uniform(rmin, rmax)
        if rng.random() < 0.5:
            ccx, phase = cx - radius, 0.0
        else:
            ccx, phase = cx + radius, math.pi
        if ccx - radius < 34 or ccx + radius > WIDTH - 34:
            continue
        if cy - radius < 34 or cy + radius > HEIGHT - 34:
            continue
        speed = rng.uniform(0.25, 0.45) * rng.choice([-1, 1])
        return {"cx": round(ccx), "cy": round(cy),
                "radius": round(radius, 1),
                "speed": round(speed, 3), "phase": round(phase, 3)}
    return None


def _add_core_motion(rng, anchor):
    """Give one placed core an orbit or a short patrol path around
    where it sits. The stored x/y is the anchor, so the core starts
    on the verified line and swings around it."""
    cx, cy = anchor
    if rng.random() < 0.5:
        orb = _small_orbit(rng, cx, cy, 20, 35)
        if orb is not None:
            return {"x": round(cx), "y": round(cy), "orbit": orb}
    dx = rng.uniform(25, 40) * rng.choice([-1, 1])
    dy = rng.uniform(-20, 20)
    px = min(max(cx + dx, 34), WIDTH - 34)
    py = min(max(cy + dy, 34), HEIGHT - 34)
    return {"x": round(cx), "y": round(cy),
            "path": {"pts": [[round(cx), round(cy)],
                             [round(px), round(py)]],
                     "speed": round(rng.uniform(25, 45), 1),
                     "phase": 0.0}}


def _place_random_fuel(rng, specs, start, station, cores, wormholes,
                       lvx, lvy):
    """A fuel canister on the verified line's route, maybe with a
    small orbit. It is a bonus, so it needs a fair spot (in the
    field, clear of planets, cores and wormhole mouths), not a
    re-flight. Returns the entry, or None when no spot fits."""
    outcome, pts, _g = _dense_flight(specs, start, lvx, lvy, station,
                                     seconds=12.0, wormholes=wormholes)
    if outcome != "dock":
        return None
    total = len(pts)
    for _try in range(12):
        fx, fy = pts[int(total * rng.uniform(0.25, 0.75))]
        fx, fy = round(fx), round(fy)
        if not (34 <= fx <= WIDTH - 34 and 34 <= fy <= HEIGHT - 34):
            continue
        if any(math.hypot(fx - _pickup_pos(c, 0.0)[0],
                          fy - _pickup_pos(c, 0.0)[1]) < 40
               for c in cores):
            continue
        if any(math.hypot(fx - sp["x"], fy - sp["y"]) < sp["r"] + 26
               for sp in specs):
            continue
        if _near_wormhole(fx, fy, wormholes):
            continue
        if rng.random() < 0.5:
            orb = _small_orbit(rng, fx, fy, 12, 25)
            if orb is not None:
                return {"x": fx, "y": fy, "orbit": orb}
        return (fx, fy)
    return None


def _random_pickups(rng, specs, start, station, cores, lvx, lvy,
                    wormholes):
    """Maybe give one core an orbit/path and maybe add a fuel
    canister to a verified random level. A moving core is kept only
    when the verified line still collects it (re-flown here); fuel
    is a bonus, so it needs only a fair spot."""
    out_cores = list(cores)
    fuel = []
    if out_cores and rng.random() < 0.4:
        idx = rng.randrange(len(out_cores))
        anchor = out_cores[idx]
        for _try in range(3):
            moved = _add_core_motion(rng, anchor)
            trial = list(out_cores)
            trial[idx] = moved
            outcome, _p, got = _dense_flight(
                specs, start, lvx, lvy, station, cores=trial,
                seconds=12.0, wormholes=wormholes)
            if outcome == "dock" and all(got):
                out_cores = trial
                break
    if rng.random() < 0.4:
        placed = _place_random_fuel(rng, specs, start, station,
                                    out_cores, wormholes, lvx, lvy)
        if placed is not None:
            fuel = [placed]
    return out_cores, fuel


def _fallback_core_ok(x, y, planets, wormholes, placed=(), start=None,
                      station=None, pair_min=25):
    """Fallback-core fairness: in bounds, clear of wormhole
    mouths, >= r+26 from every planet, >= 60 from the start and
    >= 46 from the station (the same rules _cores_on_detour
    enforces), and clear of cores already placed. Checks run on
    the rounded coords that get stored, with 1 px of margin on
    the start/station rules so rounding cannot shave a core
    under 60/46 px."""
    x, y = round(x), round(y)
    if not (34 <= x <= WIDTH - 34 and 34 <= y <= HEIGHT - 34):
        return False
    if start is not None and math.hypot(x - round(start[0]),
                                        y - round(start[1])) < 61:
        return False
    if station is not None and math.hypot(
            x - round(station[0]), y - round(station[1])) < 47:
        return False
    if _near_wormhole(x, y, wormholes):
        return False
    if any(math.hypot(x - px, y - py) < r + 26
           for (px, py, r) in planets):
        return False
    return all(math.hypot(x - qx, y - qy) >= pair_min
               for (qx, qy) in placed)


def _core_triangle(cores):
    """Area of the triangle through first/middle/last core - the
    spread rule _cores_on_detour enforces (>= 900 px^2)."""
    (x1, y1) = cores[0]
    (x2, y2) = cores[len(cores) // 2]
    (x3, y3) = cores[-1]
    return abs(x1 * (y2 - y3) + x2 * (y3 - y1)
               + x3 * (y1 - y2)) / 2


def _settle_cores(pts, si, n_cores, planets, wormholes, start,
                  station):
    """Settle-path core placement: cores on the verified design
    flight (so they stay collectable), held to the same fairness
    rules as the detour path - >= 60 from the start (never
    relaxed), >= 46 from the station, >= 55 apart, triangle
    >= 900. Each core searches the whole flight nearest-first
    from its ideal spot. When a full set cannot fit, the count
    steps down (never below 2) rather than the rules bending;
    None means even 2 fair cores do not fit this flight, and the
    caller tries another layout or the fixed fallback level."""
    for count in range(n_cores, 1, -1):
        fracs = [0.25 + 0.57 * i / (count - 1) for i in range(count)]
        cores = []
        for frac in fracs:
            j0 = int(si * frac)
            found = None
            for dj in range(si):
                for j in (j0 + dj, j0 - dj):
                    if 0 <= j < si and _fallback_core_ok(
                            pts[j][0], pts[j][1], planets, wormholes,
                            cores, start=start, station=station,
                            pair_min=55):
                        found = (round(pts[j][0]), round(pts[j][1]))
                        break
                if found is not None:
                    break
            if found is None:
                cores = None
                break
            cores.append(found)
        if cores is None:
            continue
        if count >= 3 and _core_triangle(cores) < 900:
            # spread the set: reposition one core along the flight
            # to the fair spot that opens the triangle widest
            best = None
            for idx in range(count):
                others = [c for i, c in enumerate(cores) if i != idx]
                for j in range(si):
                    x, y = round(pts[j][0]), round(pts[j][1])
                    if not _fallback_core_ok(
                            x, y, planets, wormholes, others,
                            start=start, station=station,
                            pair_min=55):
                        continue
                    trial = cores[:idx] + [(x, y)] + cores[idx + 1:]
                    area = _core_triangle(trial)
                    if best is None or area > best[0]:
                        best = (area, trial)
            if best is None or best[0] < 900:
                continue
            cores = best[1]
        return cores
    return None

def generate_random_level():
    seed = random.randrange(100000)
    rng = random.Random(seed)
    budget = [900]
    deadline = time.time() + 1.4   # the Random button must stay snappy:
                                   # past the deadline, stop searching
                                   # and settle for a simpler layout
    for _attempt in range(80):
        if time.time() > deadline:
            budget[0] = 0
        n = rng.choice([2, 3, 3, 4, 4, 5])
        start = (rng.uniform(50, 110), rng.uniform(90, 510))
        planets = []
        tries = 0
        while len(planets) < n and tries < 90:
            tries += 1
            px, py = rng.uniform(170, 800), rng.uniform(85, 515)
            r = rng.uniform(18, 38)
            if math.hypot(px - start[0], py - start[1]) < r + 130:
                continue
            if any(math.hypot(px - qx, py - qy) < r + qr + 70
                   for (qx, qy, qr) in planets):
                continue
            planets.append((px, py, r))
        if len(planets) < n:
            continue
        specs = [{"x": px, "y": py, "r": r,
                  "color": PLANET_COLORS[i % len(PLANET_COLORS)],
                  "label": f"R{i + 1}"}
                 for i, (px, py, r) in enumerate(planets)]
        wormholes = _random_features(rng, specs, planets, start)
        # Planet positions at t=0: _random_features may have
        # given a planet an orbit/path, which moves it off the
        # (px, py) in the `planets` tuples. Core checks must use
        # where the planets actually are, or cores land inside
        # a crash zone.
        planets_t0 = [(q[0], q[1], q[2])
                      for q in planet_snapshot(specs, 0.0)]
        base = math.atan2(300 - start[1], 480 - start[0])
        ang = base + rng.uniform(-0.55, 0.55)
        power = rng.uniform(95, 205)
        vx, vy = math.cos(ang) * power, math.sin(ang) * power
        _outcome, pts, _got = _dense_flight(specs, start, vx, vy,
                                            (-9999, -9999), seconds=12.0,
                                            wormholes=wormholes)
        total = len(pts)
        if total < 300:
            continue
        cand = []
        for i in range(int(total * 0.45), total - 1, 6):
            px, py = pts[i]
            if not (45 <= px <= WIDTH - 45 and 45 <= py <= HEIGHT - 45):
                continue   # the design flight can leave the field; the
                           # station must not - it would be invisible
            # t=0 positions: a moving planet is not where its
            # spec tuple sits, and the station must clear where
            # the planet actually is when the mission opens
            if all(math.hypot(px - qx, py - qy) > qr + 50
                   for (qx, qy, qr) in planets_t0):
                cand.append(i)
        if not cand:
            continue
        si = rng.choice(cand)
        station = pts[si]
        n_cores = rng.choice([2, 3, 3, 4, 5])
        fracs = [0.25 + 0.57 * i / (n_cores - 1) for i in range(n_cores)]
        cores = None
        a0 = math.atan2(vy, vx)
        p0 = math.hypot(vx, vy)
        for da_deg in (6, -6, 9, -9, 12, -12, 16, -16, 20, -20,
                       25, -25, 30, -30):
            if cores is not None or budget[0] <= 0:
                break
            for f in (1.0, 0.93, 1.07, 0.86, 1.15):
                if budget[0] <= 0:
                    break
                budget[0] -= 1
                ang_b = a0 + math.radians(da_deg)
                pow_b = p0 * f
                outcome_b, pts_b, _g = _dense_flight(
                    specs, start, math.cos(ang_b) * pow_b,
                    math.sin(ang_b) * pow_b, station, seconds=12.0,
                    wormholes=wormholes)
                if outcome_b != "dock":
                    continue
                placed = None
                for shift in (0.0, -0.07, 0.07):
                    fset = [min(max(fr + shift, 0.08), 0.92)
                            for fr in fracs]
                    placed = _cores_on_detour(pts_b, planets_t0, start,
                                              station, pts, fset,
                                              wormholes=wormholes)
                    if placed is not None:
                        break
                if placed is None:
                    continue
                outcome_c, _p2, got_c = _dense_flight(
                    specs, start, math.cos(ang_b) * pow_b,
                    math.sin(ang_b) * pow_b, station, cores=placed,
                    seconds=12.0, wormholes=wormholes)
                if outcome_c == "dock" and all(got_c):
                    cores = placed
                    line_vx = math.cos(ang_b) * pow_b
                    line_vy = math.sin(ang_b) * pow_b
                    break
        if cores is None:
            if budget[0] > 150:
                continue   # budget remains: try a fresh layout rather
                           # than settle for cores lined up on the path
            cores = _settle_cores(pts, si, n_cores, planets_t0,
                                  wormholes, start, station)
            if cores is None:
                if time.time() > deadline:
                    break
                continue
            outcome, _p, got = _dense_flight(specs, start, vx, vy,
                                             station, cores=cores,
                                             seconds=12.0,
                                             wormholes=wormholes)
            if not (outcome == "dock" and all(got)):
                if time.time() > deadline:
                    break
                continue
            line_vx, line_vy = vx, vy
        # the line that verified the cores: one core may start
        # moving around its spot, and a fuel canister may join it -
        # a moving core is kept only if the same line still
        # collects it
        cores, fuel = _random_pickups(rng, specs, start, station,
                                      cores, line_vx, line_vy,
                                      wormholes)
        # Bigger fields earn more burns: 2-3 planets keep the classic
        # 3 burns, then the budget matches the planet count.
        max_burns = max(3, len(planets))
        level = {"name": f"Random #{seed}",
                 "sub": "A generated mission - verified beatable "
                        "before it reached you.",
                 "start": (round(start[0]), round(start[1])),
                 "target": (round(station[0]), round(station[1])),
                 "par": max_burns // 2, "max_burns": max_burns,
                 "planets": specs,
                 "cores": cores}
        if wormholes:
            level["wormholes"] = wormholes
        if fuel:
            level["fuel"] = fuel
        return level
    return _fallback_random_level(seed)


def _fallback_random_level(seed):
    """The Random generator's last resort, used when 80 layouts in a
    row fail to place: a fixed, deliberately easy 2-planet level
    instead of a renamed campaign mission. The old fallback returned
    M1 (1 planet), which broke the generator's own 2-5 planet
    contract. The layout is a straight horizontal shot - start
    (70, 300) to station (890, 300) at power 150, cores on the line
    - with both planets parked well off the line, so the line docks
    with all 3 cores. Each candidate geometry is flown with
    _dense_flight before it is returned; if the sim ever refuses
    them all (it cannot in live play - the geometries are fixed),
    the last one is returned anyway, still a 2-planet level."""
    start = (70, 300)
    station = (890, 300)
    cores = [[300, 300], [520, 300], [740, 300]]
    specs = None
    for top_y, bot_y in ((110, 490), (90, 510), (70, 530)):
        specs = [{"x": 320, "y": top_y, "r": 20,
                  "color": PLANET_COLORS[0], "label": "R1"},
                 {"x": 640, "y": bot_y, "r": 20,
                  "color": PLANET_COLORS[1], "label": "R2"}]
        outcome, _pts, got = _dense_flight(
            specs, start, 150.0, 0.0, station,
            cores=[tuple(c) for c in cores], seconds=12.0)
        if outcome == "dock" and all(got):
            break
    max_burns = max(3, len(specs))
    return {"name": f"Random #{seed}",
            "sub": "A generated mission - verified beatable "
                   "before it reached you.",
            "start": start, "target": station,
            "par": max_burns // 2, "max_burns": max_burns,
            "planets": specs, "cores": cores}


_instance_lock = None


def acquire_single_instance():
    """True only for the first running copy. The lock is a localhost
    socket held open for the life of the process - a second copy can't
    bind it, so it knows to step aside. Freed automatically on exit."""
    global _instance_lock
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.bind(("127.0.0.1", 47813))
        sock.listen(1)
    except OSError:
        return False
    _instance_lock = sock
    return True


def focus_existing_window():
    """Bring the already-running game window to the front (Windows).

    Windows blocks background processes from stealing the foreground,
    so a plain SetForegroundWindow silently fails and the launch looks
    like a glitch - the icon just flashes. A brief Alt press first
    lifts that lock for this process, which makes the call work."""
    if sys.platform.startswith("win"):
        try:
            import ctypes
            user32 = ctypes.windll.user32
            hwnd = user32.FindWindowW(
                None, "Orbital - gravity slingshot puzzles")
            if hwnd:
                user32.keybd_event(0x12, 0, 0, 0)   # Alt down
                user32.keybd_event(0x12, 0, 2, 0)   # Alt up
                user32.ShowWindow(hwnd, 9)          # SW_RESTORE
                user32.BringWindowToTop(hwnd)
                user32.SetForegroundWindow(hwnd)
        except Exception:
            pass


def main():
    # DPI awareness first (Windows): without it, Windows bitmap-stretches
    # the window by the display scale (150% on some setups), which blurs
    # everything and can push the bottom rows off the screen. With it,
    # the game renders at native pixels and Tk sizes the window itself.
    if sys.platform.startswith("win"):
        try:
            import ctypes
            try:
                ctypes.windll.shcore.SetProcessDpiAwareness(2)
            except Exception:
                ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass
    if not acquire_single_instance():
        focus_existing_window()
        return
    root = tk.Tk()
    try:
        _icon = tk.PhotoImage(data=ICON_PNG_B64)
        root.iconphoto(True, _icon)
        root._icon_ref = _icon    # keep a reference so Tk doesn't drop it
    except Exception:
        pass                      # icon is cosmetic; never block launch
    # Keep the window hidden until the game is built and the
    # startup scale guard has run: building at a saved 2.00x and
    # then shrinking would otherwise show a huge window for a
    # frame first (the same ghost the rebuild hiding fixes).
    root.withdraw()
    game = OrbitalGame(root)
    game._clamp_scales_to_screen()
    root.deiconify()
    root.mainloop()


if __name__ == "__main__":
    main()
