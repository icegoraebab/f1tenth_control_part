cmake_minimum_required(VERSION 3.8)
project(f1mini_sim)

find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)

# 파이썬 패키지(모듈) 설치
ament_python_install_package(${PROJECT_NAME})

# 실행 스크립트(콘솔 엔트리 대신 직접 지정도 가능)
install(PROGRAMS
  f1mini_sim/waypoint_collector.py
  f1mini_sim/kinematic_acker_sim.py
  f1mini_sim/pure_pursuit_node.py
  DESTINATION lib/${PROJECT_NAME}
)

# 데이터(런치/파라미터/리소스)
install(DIRECTORY launch params resource
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
