# set(COMPONENT_SRCS logFunction.c)
# set(COMPONENT_ADD_INCLUDEDIRS ./ )
# register_component()
idf_component_register(
    SRCS logFunction.c
    INCLUDE_DIRS .
    REQUIRES trace_resource)
if (CONFIG_ENERGY_TRACING)
  idf_build_set_property(INCLUDE_DIRECTORIES ${CMAKE_CURRENT_LIST_DIR} APPEND)
endif()