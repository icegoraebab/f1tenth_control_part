from setuptools import find_packages
from setuptools import setup

setup(
    name='f1mini_sim',
    version='0.0.1',
    packages=find_packages(
        include=('f1mini_sim', 'f1mini_sim.*')),
)
