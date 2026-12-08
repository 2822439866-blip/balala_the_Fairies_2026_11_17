idf_component_register(SRCS  "app.cpp" "tflite_quant_model.cc"
                    INCLUDE_DIRS "."
                    REQUIRES driver esp_timer freertos esp_driver_i2c log)
