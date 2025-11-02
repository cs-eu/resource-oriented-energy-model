#include <string.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/event_groups.h"
#include "esp_system.h"
#include "esp_log.h"
#include <esp_task_wdt.h> 
#include "driver/uart.h"
#include "esp_pm.h"
#include "esp_app_trace.h"

void TraceTaskSwitchIn(char* c);