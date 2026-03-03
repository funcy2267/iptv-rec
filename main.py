#!/usr/bin/python3

import os
import subprocess
import platform
import argparse
import time
from datetime import datetime

PlatformName = platform.system()
output_ext = ".mpg"

# Parse arguments
parser = argparse.ArgumentParser(description='Record or preview IPTV streams.')
parser.add_argument('stream_link', help='IPTV stream link (M3U8, TS, etc.)')
parser.add_argument('--record', '-r', action="store_true", help='enable recording')
parser.add_argument('--preview', '-p', action="store_true", help='enable preview')
parser.add_argument('--output', '-o', default="rec_"+datetime.now().strftime("%Y-%m-%d_%H-%M-%S")+output_ext, help='output file for recording ('+output_ext+')')
parser.add_argument('--timeout', '-t', type=int, default=0, help='timeout for given task in seconds (if not specified, you quit with enter)')
parser.add_argument('--host', default="127.0.0.1", help='use custom host for VLC server')
parser.add_argument('--port', default="8989", help='use custom port for VLC server')
args = parser.parse_args()
arg_stream_link_input = args.stream_link
arg_mode_server = True
arg_mode_record = args.record
arg_mode_preview = args.preview
arg_timeout = args.timeout
arg_output = args.output
VLC_SERVER_HOST = args.host
VLC_SERVER_PORT = args.port
VLC_SERVER_URL = VLC_SERVER_HOST+':'+VLC_SERVER_PORT

# Detect current platform and set binary paths
if PlatformName == "Linux":
    VLC_BIN = "vlc"
if PlatformName == "Windows":
    VLC_BIN = os.environ['PROGRAMFILES']+'/VideoLAN/VLC/vlc.exe'

# Set timeout if defined and start VLC processes
def vlc_start(vlc_stream_link):
    if arg_timeout > 0:
        TIMEOUT_ARG = ['--run-time='+str(arg_timeout)]
    else:
        TIMEOUT_ARG = []
    if arg_mode_server == True:
        VLC_ARGS = ['-I', 'dummy', vlc_stream_link, '--sout', '#standard{access=http,mux=ts,dst='+VLC_SERVER_URL+'}', '--sout-all', '--sout-keep', '--repeat'] + TIMEOUT_ARG
        global sp_vlc_server
        sp_vlc_server = subprocess.Popen([VLC_BIN] + VLC_ARGS)
        print("VLC server started.")
    if arg_mode_record == True:
        VLC_ARGS = ['-I', 'dummy', 'http://'+VLC_SERVER_URL, '--sout', '#standard{access=file,mux=ts,dst='+arg_output+'}', '--sout-all'] + TIMEOUT_ARG
        global sp_vlc_record
        sp_vlc_record = subprocess.Popen([VLC_BIN] + VLC_ARGS)
        print("VLC recording started.")
    if arg_mode_preview == True:
        VLC_ARGS = ['http://'+VLC_SERVER_URL] + TIMEOUT_ARG
        global sp_vlc_preview
        sp_vlc_preview = subprocess.Popen([VLC_BIN] + VLC_ARGS)
        print("VLC preview started.")

# Terminate VLC processes
def vlc_terminate():
    if arg_mode_server == True:
        sp_vlc_server.terminate()
        print("VLC server terminated.")
    if arg_mode_record == True:
        sp_vlc_record.terminate()
        print("VLC recording terminated.")
    if arg_mode_preview == True:
        sp_vlc_preview.terminate()
        print("VLC preview terminated.")

stream_link_to_use = arg_stream_link_input
print("Stream: " + stream_link_to_use)
print("Target: " + VLC_SERVER_URL)
vlc_start(stream_link_to_use)
if arg_timeout != 0:
    time.sleep(arg_timeout)
else:
    input("Press enter to quit...")
vlc_terminate()
