import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'rov_control'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='yashas',
    maintainer_email='yashas.manjunath007@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'rov_teleop = rov_control.rov_teleop:main',
            'rov_mixer = rov_control.rov_mixer:main',
            'serial_bridge = rov_control.serial_bridge:main',
            'camera_node = rov_control.camera_node:main',
        ],
    },
)
