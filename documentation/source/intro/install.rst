.. _intro-install:

==================
Installation Guide
==================

.. _faq-python-versions:

Supported Python versions
=========================

Chemspyd requires Python 3.9+ on any Windows machine.

.. _intro-install-chemspyd:

Installing Chemspyd
===================

Chemspyd is available as a Python package on PyPI.

You can install Chemspyd via::

    pip install chemspyd

We strongly recommend that you install Chemspyd in :ref:`a dedicated virtualenv <intro-using-virtualenv>`,
to avoid conflicting with your system packages.

For more detailed and instructions, as well as
troubleshooting information, please continue reading.


Chemspeed Manager App
=====================

Chemspyd uses a pre-written Manager app to interact with the Chemspeed platform.
For your platform, simply create a Manager app and specify your instrument configurations.
Copy the tasks from one of the manager apps from :code:`chemspyd/data` into your manager app.

.. note::
    We strongly recommend using :ref:`Chemspyd naming convention <intro-naming-convention>`
    when creating your instrument configuration.

.. warning::
    Known Issue: Missing :code:`zones.csv` file

    The :code:`zones.csv` file is not automatically created during Chemspyd's installation process. This is a known issue that will be addressed in a future release.

    To work around this issue, you can create the :code:`zones.csv` file manually by following these steps:
        #. Copy the syntax of the provided zones.csv file located in the :code:`chemspyd/data` directory.
        #. Create a new file called :code:`zones.csv` in the same location as your command, return, and status files.
        #. Update the names in the :code:`zones.csv` file to match your system's zones.
    By following these steps, you should be able to create the necessary :code:`zones.csv` file and continue using Chemspyd.

Things that are good to know
----------------------------

Chemspyd is written in pure Python but writing the initial configuration of your Chemspeed platform
is done via the :ref:`Chemspeed API <intro-install-chemspeed-api>` using VBScript. Make sure you have the Chemspeed API installed in addition
to the AutoSuite software.


.. _intro-using-virtualenv:

Using a virtual environment (recommended)
-----------------------------------------

We recommend installing Chemspyd inside a virtual environment
on all platforms.

.. _intro-install-chemspeed-api:

Chemspeed API
-------------

Make sure you have the Chemspeed API installed on your computer.
This is required for generating your instrument configuration file.
All Windows computers come with VBScript already installed, so additional
installation of VBScript is not required.

.. _intro-install-troubleshooting:

Troubleshooting
===============

Please refer to `issues`_.

.. _Python: https://www.python.org/
.. _pip: https://pip.pypa.io/en/latest/installing/
.. _issues: https://gitlab.com/aspuru-guzik-group/self-driving-lab/instruments/chemspyd/-/issues