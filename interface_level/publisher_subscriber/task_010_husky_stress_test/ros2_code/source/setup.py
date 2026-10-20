from setuptools import setup, find_packages
from glob import glob

package_name = 'task_010_husky_stress_test'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.py')),
        ('share/' + package_name + '/urdf', glob('urdf/*.xacro')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='dev',
    maintainer_email='dev@example.com',
    description='Husky stress test - ROS2 translation',
    license='BSD',
    entry_points={
        'console_scripts': [
            'spawn_model_stub = task_010_husky_stress_test.spawn_model_stub:main',
            'generate_robot_description = task_010_husky_stress_test.robot_description_gen:main',
        ],
    },
)
