#include "logFunction.h"
#include <inttypes.h>
#include "freertos/task.h"
#include <stdio.h>
#include <inttypes.h>
#include "esp_app_trace.h"
#include "esp_timer.h"
#include "trace_resource.h"

void TraceTaskSwitchIn(char* c) {
    void *buf;
    uint8_t len;
    // construct protobuf message
    TraceMessage msg = TRACE_MESSAGE__INIT;
    if (xPortGetCoreID() == 0) {
        msg.resource = RESOURCE__ESP32_CORE0;
    } else {
        msg.resource = RESOURCE__ESP32_CORE1;
    }
    if (c[0] == 'I' && c[1] == 'D' && c[2] == 'L' && c[3] == 'E') { // strcmp not possible due to small stack-size
        msg.state = STATE__IDLE;
        msg.substate = "";
    } else {
        msg.state = STATE__RUNNING;
        msg.substate = get_cpu_freq();
    }
    msg.task = c;
    msg.timestamp = esp_timer_get_time();
    len = trace_message__get_packed_size(&msg);
    buf = malloc(len);
    trace_message__pack(&msg, buf);
    // write message to buffer and flush
    esp_apptrace_write(ESP_APPTRACE_DEST_JTAG, buf, len, ESP_APPTRACE_TMO_INFINITE);
    esp_apptrace_flush(ESP_APPTRACE_DEST_JTAG, ESP_APPTRACE_TMO_INFINITE);
    free(buf);
}
