cmake_minimum_required(VERSION 3.16)
project(HeatSolver1D LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

if(MSVC)
    add_compile_options(/W4)
else()
    add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# 1. Solver-Bibliothek
add_library(solver
    src/solver.cpp
)
target_include_directories(solver PUBLIC include)

# 2. CLI-Hauptprogramm
add_executable(heat1d
    src/main.cpp
)
target_link_libraries(heat1d PRIVATE solver)

# 3. Tests & Catch2
include(CTest)
if(BUILD_TESTING)
    include(FetchContent)
    FetchContent_Declare(
        Catch2
        GIT_REPOSITORY https://github.com/catchorg/Catch2.git
        GIT_TAG        v3.5.2
    )
    FetchContent_MakeAvailable(Catch2)

    add_executable(solver_tests tests/test_solver.cpp)
    target_link_libraries(solver_tests PRIVATE solver Catch2::Catch2WithMain)

    include(Catch)
    catch_discover_tests(solver_tests)
endif()
