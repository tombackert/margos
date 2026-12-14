cmake_minimum_required(VERSION 3.18)
project(MargosPlugins CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
# compile_commands.json for clang-tidy
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE "Release" CACHE STRING "Build type" FORCE)
endif()

option(MARGOS_WERROR "Treat compiler warnings as errors (CI turns this on)" OFF)

# Find ARGoS. Its ARGoSConfig.cmake looks for its CMake modules only under /usr,
# /usr/local and /opt: point it at them for an ARGoS under CMAKE_PREFIX_PATH
file(TO_CMAKE_PATH "$ENV{CMAKE_PREFIX_PATH}" _env_prefix_path)
find_path(ARGOS_CMAKE_DIR FindARGoSQTOpenGL.cmake
  PATHS ${CMAKE_PREFIX_PATH} ${_env_prefix_path}
  PATH_SUFFIXES share/argos3/cmake
  NO_DEFAULT_PATH)
find_package(ARGoS REQUIRED)

# Find ZeroMQ
find_package(cppzmq REQUIRED)

# ARGoS and the vendored json.hpp are third-party: SYSTEM keeps their warnings out of ours
include_directories(SYSTEM ${ARGOS_INCLUDE_DIRS} "${CMAKE_SOURCE_DIR}/common")

add_compile_options(-Wall -Wextra)
if(CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  # CMake drops include dirs the compiler searches anyway, such as /usr/local/include,
  # so SYSTEM does not reach an ARGoS installed there: name its headers system ones
  add_compile_options(--system-header-prefix=argos3/)
endif()
if(MARGOS_WERROR)
  add_compile_options(-Werror)
endif()

# Add subdirectories
add_subdirectory(controllers)
add_subdirectory(loop_functions)
