from setuptools import setup

package_name = 'f1mini_sim'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/sim_minimal.launch.py']),
        ('share/' + package_name + '/params', ['params/pure_pursuit.yaml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='you',
    maintainer_email='you@example.com',
    description='RViz Publish Point -> Path -> Pure Pursuit',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'waypoint_collector = f1mini_sim.waypoint_collector:main',
            'kinematic_acker_sim = f1mini_sim.kinematic_acker_sim:main',
            'pure_pursuit_node = f1mini_sim.pure_pursuit_node:main',
        ],
    },
)
