#include "esp_log.h"
#include "esp_app_trace.h"
#include "esp_pm.h"
#include "trace_resource.h"
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include "tracemessage.pb-c.h"
#include <string.h>

#define BEACON_INTERVAL "204800us"

esp_err_t trace_resource(Resource resource, State state, char *substate) {
    if (!esp_apptrace_host_is_connected(ESP_APPTRACE_DEST_JTAG)) { 
        return ESP_ERR_INVALID_STATE; // JTAG host not connected
    }
    void *buf;
    uint8_t len;
    // construct protobuf message
    TraceMessage msg = TRACE_MESSAGE__INIT;
    msg.resource = resource;
    msg.state = state;
    if (resource == RESOURCE__ESP32) {
        msg.substate = get_cpu_freq();
    } else if (resource == RESOURCE__NVS && state == STATE__INITIALIZING) {
        msg.substate = get_cpu_freq();
    } else if (resource == RESOURCE__WIFI && state == STATE__IDLE) {
        msg.substate = BEACON_INTERVAL;
    } else {
        msg.substate = substate;
    }
    msg.task = pcTaskGetTaskName(NULL);
    msg.timestamp = esp_timer_get_time();
    len = trace_message__get_packed_size(&msg);
    buf = malloc(len);
    trace_message__pack(&msg, buf);
    // write message to buffer and flush
    esp_err_t write_err = esp_apptrace_write(ESP_APPTRACE_DEST_JTAG, buf, len, ESP_APPTRACE_TMO_INFINITE);
    if (write_err != ESP_OK) {
        free(buf);
        return write_err;
    }
    esp_err_t flush_err = esp_apptrace_flush(ESP_APPTRACE_DEST_JTAG, ESP_APPTRACE_TMO_INFINITE);
    free(buf);
    return flush_err;
}

char *get_cpu_freq() {
    static char cpu_freq[10]; 
    // get configuration
    rtc_cpu_freq_config_t out_config;
    rtc_clk_cpu_freq_get_config(&out_config);
    // determine cpu frequency
    snprintf(cpu_freq, 10, "FREQ%d", out_config.freq_mhz);
    return cpu_freq;
}