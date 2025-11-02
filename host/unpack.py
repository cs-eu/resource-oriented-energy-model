import influxdb_client, os, time, sys
from datetime import datetime
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS
sys.path.insert(1, "protobuf")      # change to protobuf path
import tracemessage_pb2 as TraceMessage
import time

influx_lines = []
start_time = time.time()

INFLUX_TOKEN = "9Ut54fX36Dp0KU7o69YhCUy4X6o-76ZipapogKAFoPdY77Vce8jG66bHmjDzS_5Eala842EykRbGXrvHiAkqfw=="
INFLUX_ORG = "CJS"
INFLUX_URL = "http://localhost:8086"
INFLUX_BUCKET = "esptrace"

MICROSEC_TO_SEC = 1000000

RESOURCES = {
    TraceMessage.Resource.BH1750 : {
        TraceMessage.State.UNINITIALIZED : { "" : 0.14 },
        TraceMessage.State.INITIALIZING : { "" : 0.21 },
        TraceMessage.State.IDLE : { "" : 0.14 },
        TraceMessage.State.RUNNING : { "" : 0.64 },
        TraceMessage.State.SLEEP : { "" : 0.14 },
        TraceMessage.State.ERR : { "" : 0.14 }
        },
    TraceMessage.Resource.DHT11 : {
        TraceMessage.State.UNINITIALIZED : { "" : 0 },
        TraceMessage.State.INITIALIZING : { "" : 0 },
        TraceMessage.State.IDLE : { "" : 0 },
        TraceMessage.State.RUNNING : { "" : 1.69 },
        TraceMessage.State.SLEEP : { "" : 0 },
        TraceMessage.State.ERR : { "" : 0 }
        },
    TraceMessage.Resource.LED_EXTERN : {
        TraceMessage.State.UNINITIALIZED : { "" : 0 },
        TraceMessage.State.INITIALIZING : { "" : 0 },
        TraceMessage.State.IDLE : { "" : 0 },
        TraceMessage.State.RUNNING : { "" : 4.92 },
        TraceMessage.State.SLEEP : { "" : 0 },
        TraceMessage.State.ERR : { "" : 0 }
        },
    TraceMessage.Resource.GPS : {  
        TraceMessage.State.UNINITIALIZED : { "" : 0 },
        TraceMessage.State.INITIALIZING : { "" : 47.22 },
        TraceMessage.State.IDLE : { "" : 39.91 },
        TraceMessage.State.RUNNING : { "" : 47.22 },
        TraceMessage.State.SLEEP : { "" : 11.31 },
        TraceMessage.State.ERR : { "" : 47.22 } 
        },
    TraceMessage.Resource.OLED : { 
        TraceMessage.State.UNINITIALIZED : { "" : 0.53 },
        TraceMessage.State.INITIALIZING : { "" : 1.41 },
        TraceMessage.State.IDLE : { "" : 19.34 },
        TraceMessage.State.RUNNING : { "" : 19.34 },
        TraceMessage.State.SLEEP : { "" : 0.53 },
        TraceMessage.State.ERR : { "" : 0.53 } 
        },
    TraceMessage.Resource.ULTRASONIC : {
        TraceMessage.State.UNINITIALIZED : { "" : 3.77 },
        TraceMessage.State.INITIALIZING : { "" : 3.94 },
        TraceMessage.State.IDLE : { "" : 3.77 },
        TraceMessage.State.RUNNING : { "" : 3.94 },
        TraceMessage.State.SLEEP : { "" : 3.77 },
        TraceMessage.State.ERR : { "" : 3.77 }
        },
    TraceMessage.Resource.RELAY : {
        TraceMessage.State.UNINITIALIZED : { "" : 0 },
        TraceMessage.State.INITIALIZING : { "" : 0 },
        TraceMessage.State.IDLE : { "" : 0 },
        TraceMessage.State.RUNNING : { "" : 104 },
        TraceMessage.State.SLEEP : { "" : 0 },
        TraceMessage.State.ERR : { "" : 0 }
        },
    TraceMessage.Resource.LORA : {
        TraceMessage.State.UNINITIALIZED : { "" : 1.83 },
        TraceMessage.State.INITIALIZING : { "" : 4.39 },
        TraceMessage.State.IDLE : { "" : 1.83 },
        TraceMessage.State.RUNNING : {  "RECV" : 20.83,
                                        "SEND" : 84.87 },
        TraceMessage.State.SLEEP : { "" : 0.00353 },
        TraceMessage.State.ERR : { "" : 1.83 }
        },
    TraceMessage.Resource.WIFI : {
        TraceMessage.State.UNINITIALIZED : { "" : 0 },
        TraceMessage.State.INITIALIZING : { "ACT" : 19.11,
                                            "CONN" : 38.32 },
        TraceMessage.State.IDLE : { "" : 81.12 },
        TraceMessage.State.RUNNING : {  "RECV" : 197.7,  
                                        "SEND" : 212.3,  
                                        "BEACON" : 73.24 },
        TraceMessage.State.SLEEP : { "" : 3.36 },
        TraceMessage.State.ERR : { "" : 0 }
        },
    TraceMessage.Resource.NVS : {
        TraceMessage.State.UNINITIALIZED : { "" : 0 },
        TraceMessage.State.INITIALIZING : { "FREQ80" : 4.54,
                                            "FREQ160" : 8.38,
                                            "FREQ240" : 13.29 }, 
        TraceMessage.State.IDLE : { "" : 0 },
        TraceMessage.State.RUNNING : { "" : 0 },
        TraceMessage.State.SLEEP : { "" : 0 },
        TraceMessage.State.ERR : { "" : 0 }
        },
    TraceMessage.Resource.ESP32 : { 
        TraceMessage.State.UNINITIALIZED : { "" : 0 },
        TraceMessage.State.INITIALIZING : { "FREQ80" : 24.61,   
                                            "FREQ160" : 30.44,  
                                            "FREQ240" : 42.13 }, 
        TraceMessage.State.IDLE : { "FREQ80" : 24.61,  
                                    "FREQ160" : 30.44, 
                                    "FREQ240" : 42.13 }, 
        TraceMessage.State.RUNNING : {  "FREQ80" : 24.61,   
                                        "FREQ160" : 30.44,  
                                        "FREQ240" : 42.13 },  
        TraceMessage.State.SLEEP : {    "LIGHT" : 2.12,
                                        "DEEP" : 0.0181 },
        TraceMessage.State.ERR : { "" : 0 }
        },
    TraceMessage.Resource.ESP32_CORE0 : { 
        TraceMessage.State.UNINITIALIZED : { "" : 0 },
        TraceMessage.State.INITIALIZING : { "" : 0 },
        TraceMessage.State.IDLE : { "" : 0 },
        TraceMessage.State.RUNNING : {  "FREQ80" : 6.83,  
                                        "FREQ160" : 13.43,  
                                        "FREQ240" : 23.63 },
        TraceMessage.State.SLEEP : { "" : 0 },
        TraceMessage.State.ERR : { "" : 0 }
        },
    TraceMessage.Resource.ESP32_CORE1 : {
        TraceMessage.State.UNINITIALIZED : { "" : 0 },
        TraceMessage.State.INITIALIZING : { "" : 0 },
        TraceMessage.State.IDLE : { "" : 0 },
        TraceMessage.State.RUNNING : {  "FREQ80" : 6.83,   
                                        "FREQ160" : 13.43,  
                                        "FREQ240" : 23.63 },
        TraceMessage.State.SLEEP : { "" : 0 },
        TraceMessage.State.ERR : { "" : 0 }
        }
}

class ConsumptionInfo:
    total_consumption = None
    task_energy = None
    resource_task_usage = None
    resource_current_consumption = None
    beacon_interval = None
    previous_beacon = 0
    scheduletime_task_core0 = None
    scheduletime_task_core1 = None
    previous_timestamp = None
    # constructor
    def __init__(self):
        self.total_consumption = []
        self.task_energy = {}
        self.resource_task_usage = {}
        self.resource_current_consumption = {}

class InfluxInfo:
    time_unit = 'us'
    token = None
    org = None
    url = None
    bucket = None
    client = None
    write_api = None
    # constructor
    def __init__(self, token, org, url, bucket):
        self.token = token
        self.org = org
        self.url = url
        self.bucket = bucket
        self.client = influxdb_client.InfluxDBClient(url=url, token=token, org=org)
        self.write_api = self.client.write_api(write_options=SYNCHRONOUS)

# return consumption of resource
def get_consumption(resource, state, substate):
    if resource in RESOURCES and state in RESOURCES[resource] and substate in RESOURCES[resource][state]:
        return RESOURCES[resource][state][substate]
    return 0

# process all protobuf messages
def process_meassages(messages, protobuf_data, influx_info, consumption_info):
    pos = 0
    while pos < len(protobuf_data):
        # parse the protobuf message
        message = TraceMessage.TraceMessage()
        message.ParseFromString(protobuf_data[:len(protobuf_data)-pos])
        message.task = message.task.replace(" ", "")
        if message.task == "":
            pos += message.ByteSize()
            continue
        # write the message content to InfluxDB and an output-file
        write_line = TraceMessage.Resource.Name(message.resource) + " state=\"" + TraceMessage.State.Name(message.state) + "\",substate=\"" + message.substate + "\",task=\"" + message.task + "\" " + str(message.timestamp) + "\n"
        out_file.write(write_line)
        influx_lines.append(write_line)
        messages.append(message)
        # add all tasks in the list for their energy consumption
        if message.task not in consumption_info.task_energy:
            consumption_info.task_energy[message.task] = 0
        # add all resources to the tasks that use them
        consumption_info.resource_current_consumption[message.resource] = get_consumption(message.resource, TraceMessage.State.UNINITIALIZED, "")
        if message.resource != TraceMessage.Resource.ESP32 and message.resource != TraceMessage.Resource.ESP32_CORE0 and message.resource != TraceMessage.Resource.ESP32_CORE1:
            if message.resource not in consumption_info.resource_task_usage:
                consumption_info.resource_task_usage[message.resource] = set()
            consumption_info.resource_task_usage[message.resource].add(message.task)
        pos += message.ByteSize()

# calculate energy of all tasks
def calculate_task_energy(message, consumption_info):
    # process resource usage of ESP32 and its cores
    if (message.resource == TraceMessage.Resource.ESP32 and message.state == TraceMessage.State.SLEEP) or consumption_info.previous_timestamp == None:
        consumption_info.previous_timestamp = message.timestamp
        return
    elif message.resource == TraceMessage.Resource.ESP32_CORE0:
        if consumption_info.scheduletime_task_core0 != None and message.timestamp > consumption_info.scheduletime_task_core0:
            consumption_info.task_energy[message.task] += ((consumption_info.resource_current_consumption[TraceMessage.Resource.ESP32] / 2) * (message.timestamp - consumption_info.scheduletime_task_core0) + consumption_info.resource_current_consumption[message.resource] * (message.timestamp - consumption_info.scheduletime_task_core0)) / MICROSEC_TO_SEC
        consumption_info.scheduletime_task_core0 = message.timestamp
    elif message.resource == TraceMessage.Resource.ESP32_CORE1:
        if consumption_info.scheduletime_task_core1 != None and message.timestamp > consumption_info.scheduletime_task_core1:
            consumption_info.task_energy[message.task] += ((consumption_info.resource_current_consumption[TraceMessage.Resource.ESP32] / 2) * (message.timestamp - consumption_info.scheduletime_task_core1) + consumption_info.resource_current_consumption[message.resource] * (message.timestamp - consumption_info.scheduletime_task_core1)) / MICROSEC_TO_SEC
        consumption_info.scheduletime_task_core1 = message.timestamp
    # process energy consumption of tasks
    for resource, tasks in consumption_info.resource_task_usage.items():
        for taskname in tasks:
            if message.timestamp > consumption_info.previous_timestamp and len(consumption_info.resource_task_usage[resource]) > 0:
                consumption_info.task_energy[taskname] += ((consumption_info.resource_current_consumption[resource] / len(consumption_info.resource_task_usage[resource])) * (message.timestamp - consumption_info.previous_timestamp)) / MICROSEC_TO_SEC
    consumption_info.previous_timestamp = message.timestamp

# calculate consumption of total system at a point in time
def calculate_total_consumption(message, consumption_info):
    # process current message and related consumption
    if message.resource == TraceMessage.Resource.OLED:
        screen_percent = message.substate.replace("%", "")
        if screen_percent.isnumeric():
            consumption_info.resource_current_consumption[message.resource] = get_consumption(message.resource, TraceMessage.State.UNINITIALIZED, "") + get_consumption(message.resource, message.state, "") * float(screen_percent)
    elif message.resource == TraceMessage.Resource.WIFI and message.state == TraceMessage.State.IDLE:
        consumption_info.beacon_interval = int(message.substate.replace("us", ""))
        consumption_info.resource_current_consumption[message.resource] = get_consumption(message.resource, message.state, "")
    else:
        consumption_info.resource_current_consumption[message.resource] = get_consumption(message.resource, message.state, message.substate)
    current_consumption = 0
    # iterate over all used resources
    for key, value in consumption_info.resource_current_consumption.items():
        current_consumption += value
    # add beacon consumption if necessary
    if consumption_info.beacon_interval != None and consumption_info.previous_beacon + consumption_info.beacon_interval <= message.timestamp:
        if consumption_info.resource_current_consumption[TraceMessage.Resource.WIFI] == get_consumption(TraceMessage.Resource.WIFI, TraceMessage.State.IDLE, ""):
            current_consumption += get_consumption(TraceMessage.Resource.WIFI, TraceMessage.State.RUNNING, "BEACON")
        consumption_info.previous_beacon = message.timestamp
    # append current consumption to list
    consumption_info.total_consumption.append((message.timestamp, current_consumption))

# write line protocol for calculated energy consumption
def write_total_consumption(total_consumption, influx_info):
    for timestamp, consumption in total_consumption:
        write_line = "ESP32_CONSUMPTION" + " consumption=" + str(consumption) + " " + str(timestamp) + "\n"
        out_file.write(write_line)
        influx_lines.append(write_line)

# write line protocol for calculated energy consumption of tasks
def write_task_consumption(task_energy, influx_info):
    for taskname, energy in task_energy.items():
        write_line = "TASK_ENERGY" + ",task=" + taskname +" energy=" + str(energy) + " " + str(0) + "\n"
        out_file.write(write_line)
        influx_lines.append(write_line)

in_filename = sys.argv[1]
out_filename = "trace.line"
in_file = open(in_filename, "rb")
out_file = open(out_filename, "w")
protobuf_data = in_file.read()

influx_info = InfluxInfo(INFLUX_TOKEN, INFLUX_ORG, INFLUX_URL, INFLUX_BUCKET)
consumption_info = ConsumptionInfo() 
messages = []

print("Started message processing at %s" % (time.time() - start_time))
process_meassages(messages, protobuf_data, influx_info, consumption_info)

print("Started consumption processing at %s" % (time.time() - start_time))
for message in reversed(messages):
    calculate_total_consumption(message, consumption_info)
    calculate_task_energy(message, consumption_info)

print("Started total consumption writing at %s" % (time.time() - start_time))
write_total_consumption(consumption_info.total_consumption, influx_info)

print("Started task consumption writing at %s" % (time.time() - start_time))
write_task_consumption(consumption_info.task_energy, influx_info)

print("Started InfluxDB writing at %s" % (time.time() - start_time))
influx_info.write_api.write(influx_info.bucket, influx_info.org, influx_lines, influx_info.time_unit)

in_file.close()
out_file.close()
