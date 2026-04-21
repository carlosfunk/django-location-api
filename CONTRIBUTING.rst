.. highlight:: shell

============
Contributing
============

Contributions are welcome, and they are greatly appreciated! Every little bit
helps, and credit will always be given.

You can contribute in many ways:

Types of Contributions
----------------------

Report Bugs
~~~~~~~~~~~

Report bugs at https://github.com/carlosfunk/django-location-api/issues.

If you are reporting a bug, please include:

* Your operating system name and version.
* Any details about your local setup that might be helpful in troubleshooting.
* Detailed steps to reproduce the bug.

Fix Bugs
~~~~~~~~

Look through the GitHub issues for bugs. Anything tagged with "bug" and "help
wanted" is open to whoever wants to implement it.

Implement Features
~~~~~~~~~~~~~~~~~~

Look through the GitHub issues for features. Anything tagged with "enhancement"
and "help wanted" is open to whoever wants to implement it.

Write Documentation
~~~~~~~~~~~~~~~~~~~

Django Location API could always use more documentation, whether as part of the
official Django Location API docs, in docstrings, or even on the web in blog posts,
articles, and such.

Submit Feedback
~~~~~~~~~~~~~~~

The best way to send feedback is to file an issue at https://github.com/carlosfunk/django-location-api/issues.

If you are proposing a feature:

* Explain in detail how it would work.
* Keep the scope as narrow as possible, to make it easier to implement.
* Remember that this is a volunteer-driven project, and that contributions
  are welcome :)

Get Started!
------------

Ready to contribute? Here's how to set up `django-location-api` for local development.

#. Fork the `django-location-api` repo on GitHub.
#. Clone your fork locally::

    $ git clone git@github.com:your_name_here/django-location-api.git

#. Ensure `uv is installed`_.
#. Install dependencies::

    $ uv sync

#. Create a branch for local development::

    $ git checkout -b name-of-your-bugfix-or-feature

   Now you can make your changes locally.

#. When you're done making changes, run the formatter, linter, and tests::

    $ uv run invoke format
    $ uv run invoke lint
    $ uv run python ./runtests.py

   Tests require PostgreSQL with the PostGIS extension. The project ships a
   Docker Compose setup if you'd prefer to run tests in a container::

    $ docker compose run --rm django python ./runtests.py

#. Commit your changes and push your branch to GitHub::

    $ git add .
    $ git commit -m "Your detailed description of your changes."
    $ git push origin name-of-your-bugfix-or-feature

#. Submit a pull request through the GitHub website.

.. _uv is installed: https://docs.astral.sh/uv/getting-started/installation/

Code Style
----------

This project uses `ruff`_ for both formatting and linting. Configuration lives
in ``pyproject.toml`` under ``[tool.ruff]``.

* Format your code with ``uv run invoke format``.
* Check formatting and lint rules with ``uv run invoke format --check`` and
  ``uv run invoke lint``.

CI will run both checks on every pull request.

.. _ruff: https://docs.astral.sh/ruff/

Pull Request Guidelines
-----------------------

Before you submit a pull request, check that it meets these guidelines:

1. The pull request should include tests.
2. If the pull request adds functionality, the docs should be updated. Put
   your new functionality into a function with a docstring, and add the
   feature to the list in README.rst.
3. The pull request should work for Python 3.9 through 3.13 and Django 4.2,
   5.1, and 5.2. GitHub Actions runs the full matrix against every pull
   request — see the CI badge on the README.

Tips
----

To run a subset of tests, pass a dotted test path to the runner::

    $ uv run python ./runtests.py tests.test_location_api.test_models

Deploying
---------

A reminder for the maintainers on how to deploy.
Make sure all your changes are committed (including an entry in ``CHANGELOG.md``).
Then run::

    $ bump2version patch  # possible: major / minor / patch
    $ git push
    $ git push --tags

GitHub Actions will run the full test matrix on the tag. To publish to PyPI,
run::

    $ uv run invoke release
