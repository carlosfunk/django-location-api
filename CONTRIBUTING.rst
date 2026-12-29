.. highlight:: shell

============
Contributing
============

Contributions are welcome. Each contributor gets credit.

You can contribute in these ways:

Types of Contributions
----------------------

Report Bugs
~~~~~~~~~~~

Report bugs at https://github.com/carlosfunk/django-location-api/issues.

In a bug report, include:

* The name and the version of your operating system.
* The details of your local setup that help to find the cause.
* The steps to reproduce the bug.

Fix Bugs
~~~~~~~~

Look through the GitHub issues for bugs. Anyone can fix an issue with the
labels "bug" and "help wanted".

Implement Features
~~~~~~~~~~~~~~~~~~

Look through the GitHub issues for features. Anyone can implement an issue
with the labels "enhancement" and "help wanted".

Write Documentation
~~~~~~~~~~~~~~~~~~~

Django Location API needs more documentation. You can write it in the
official docs, in docstrings, or in blog posts and articles.

Submit Feedback
~~~~~~~~~~~~~~~

To send feedback, file an issue at https://github.com/carlosfunk/django-location-api/issues.

If you propose a feature:

* Explain in detail how it would work.
* Keep the scope narrow, so that the feature is easy to implement.
* Volunteers maintain this project, and contributions are welcome.

Get Started
-----------

Set up ``django-location-api`` for local development with these steps.

#. Fork the ``django-location-api`` repo on GitHub.
#. Clone your fork locally::

    $ git clone git@github.com:your_name_here/django-location-api.git

#. `Install uv`_.
#. Install the dependencies::

    $ uv sync

#. Create a branch for local development::

    $ git checkout -b name-of-your-bugfix-or-feature

   Make your changes on this branch.

#. After your changes, run the formatter, the linter, the type checker and
   the tests::

    $ uv run invoke format
    $ uv run invoke lint
    $ uv run invoke typecheck
    $ uv run python ./runtests.py

   The tests need PostgreSQL with the PostGIS extension. To run the tests in
   a container, use the Docker Compose setup of the project::

    $ docker compose run --rm django python ./runtests.py

#. Commit your changes and push your branch to GitHub::

    $ git add .
    $ git commit -m "Your detailed description of your changes."
    $ git push origin name-of-your-bugfix-or-feature

#. Submit a pull request through the GitHub website.

.. _Install uv: https://docs.astral.sh/uv/getting-started/installation/

Code Style
----------

This project uses `ruff`_ to format and to lint the code. The configuration
is in ``pyproject.toml`` under ``[tool.ruff]``.

* Format your code with ``uv run invoke format``.
* Check the format and the lint rules with ``uv run invoke format --check``
  and ``uv run invoke lint``.

This project uses `ty`_ to check the types. The configuration is in
``pyproject.toml`` under ``[tool.ty]``.

* Check the types with ``uv run invoke typecheck``.

CI runs these checks on each pull request.

.. _ruff: https://docs.astral.sh/ruff/
.. _ty: https://docs.astral.sh/ty/

Pull Request Guidelines
-----------------------

Before you submit a pull request, check that it meets these guidelines:

1. The pull request includes tests.
2. If the pull request adds a feature, update the docs. Put the feature in a
   function with a docstring. Update ``README.rst`` when the change affects a
   section of it.
3. The pull request works on each Python and Django version that CI tests.
   The matrix in ``.github/workflows/ci.yml`` lists the tested versions.
   GitHub Actions runs the full matrix on each pull request.

Tips
----

To run a subset of the tests, pass a dotted test path to the runner::

    $ uv run python ./runtests.py tests.test_location_api.test_models

To run the tests on another Django version, install it and run the tests with
``--no-sync``. Without ``--no-sync``, ``uv run`` installs the versions of
``uv.lock`` again::

    $ uv pip install "django~=5.2.0"
    $ uv run --no-sync python ./runtests.py

To create a migration for the concrete ``location_api`` app, run
``makemigrations`` in the basic example project::

    $ docker compose run --rm django python examples/basic/manage.py makemigrations location_api

The commands that run the two example projects are in ``examples/README.md``.

Deploying
---------

The maintainers release a version with these steps.

1. On the pull request branch, add an entry to ``CHANGELOG.rst`` under a
   heading with the new version and the date.
2. On the same branch, set the new version without a tag::

    $ uv run bumpversion patch --no-tag  # possible: major / minor / patch

   ``bumpversion`` rewrites ``.bumpversion.cfg`` and removes its comment.
   Restore the comment before you push, so that the commit changes only the
   version line in that file.
3. Merge the pull request and wait for the CI run on ``main`` to pass.
4. Tag the merge commit and push the tag. A tag made on the branch points at
   the wrong commit after a squash or rebase merge::

    $ git switch main && git pull
    $ git tag -a v0.3.1 -m v0.3.1
    $ git push origin v0.3.1

5. The tag push starts ``.github/workflows/release.yml``. The workflow stops
   when the tag is not ``v`` plus the ``version`` in ``pyproject.toml``. It
   builds the package and publishes it to PyPI with trusted publishing, so the
   repository holds no token. A version number on PyPI cannot be used again.
   After the upload to PyPI, the workflow creates the GitHub release for the
   tag. The release notes are the ``CHANGELOG.rst`` section for the version.
   The release files are the sdist and the wheel. The workflow fails when
   ``CHANGELOG.rst`` has no section for the version.

   One-time setup: add a trusted publisher of type GitHub Actions at
   https://pypi.org/manage/project/django-location-api/settings/publishing/
   with owner ``carlosfunk``, repository ``django-location-api``, workflow
   ``release.yml`` and environment ``pypi``.

   Fallback when the workflow fails: create an API token at
   https://pypi.org/manage/account/token/ with the scope
   "Project: django-location-api", then run::

    $ read -s UV_PUBLISH_TOKEN && export UV_PUBLISH_TOKEN
    $ uv run invoke release
