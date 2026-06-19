from setuptools import setup, find_packages
import os
from glob import glob

package_name = 'chmp_inference'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
    ],
    # NOTE: `conformal_human_motion_prediction` is the core JAX/Python library the nodes
    # import. colcon/ament does NOT pip-resolve install_requires, so this entry is purely
    # documentary. The library is provided by chmp_workspace via `pip install -e` into the
    # same Python environment that sources this ROS2 overlay. See README.
    install_requires=['setuptools', 'conformal_human_motion_prediction'],
    zip_safe=True,
    maintainer='Jakob Thumm',
    maintainer_email='jakob.thumm@web.de',
    description='ROS2 nodes for real-time human pose estimation and motion prediction '
                'with uncertainty quantification on streamed RGB-D images.',
    license='MIT',
    entry_points={
        'console_scripts': [
            'pose_pipeline = chmp_inference.pose_pipeline_node:main',
            'pose_pipeline_with_queue = chmp_inference.pose_pipeline_with_queue_node:main',
        ],
    },
)
