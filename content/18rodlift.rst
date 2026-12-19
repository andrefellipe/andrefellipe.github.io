Under Pressure
##############

:date: 12-19-2026 10:43
:modified: 12-19-2026 10:43
:tags: rodlift
:category: work
:slug: rodlift
:authors: Andre Fellipe da Silva
:summary: I built a Python library about oil wells. This post was written to the sound of Queen's `Hot Space`_. You can listen one of the songs here_.

It's called rodlift_, it's open source, and version 1.0.0 came out on December 15.

Let me back up a little.

During my time at the Federal University of Rio Grande do Norte, I participated in a project where I refactored FORTRAN 77 code to Java to develop a set of tools to develop sucker-rod pumping systems. It ended up being part of a larger library and application with Spring Boot and Angular. Recently, I decided to redo the work in Python and release a package with such library, an experiment on how to develop packages and software engineering best practices with the help of Artificial Intelligence. Thanks, Claude Code.

I am not sure if you know, but many oil wells don't flow by themselves. Something has to lift the oil to the surface, and the classic something is the sucker-rod pump: the pumpjack, the nodding donkey you've probably seen in some movie, moving a string of steel rods up and down inside the well, with a small pump at the bottom, sometimes more than a kilometre down. It's the oldest way of lifting oil from a well and the one with the most installations in the world.

To design one of these wells, or to figure out why one stopped behaving, engineers chain together a bunch of published methods: the properties of the oil, gas and water; the pressure along the tubing as the mixture flows up; how much the reservoir delivers at a given pressure; the wave equation of the rod string, which stretches like a giant rubber band (a very heavy, very expensive rubber band); the geometry of the pumping unit; the torque on its gearbox.

Here's the thing that bothered me: the methods are public, most of them for decades. The code mostly isn't. It lives in commercial programs, in spreadsheets and in programs written inside companies and universities, which nobody else can read, test or build upon. When I looked around, I found open-source code for fluid properties and for flow in pipes, but not a package you can pip install that predicts how a rod pump behaves inside its well.

So, I created rodlift. What's inside:

- Black-oil fluid properties, with the classic correlations (Standing, Vazquez–Beggs, Glasø and friends);
- 25 multiphase pressure-gradient correlations, from Beggs–Brill to Hagedorn–Brown, plus pressure and temperature traverses along wells and pipelines;
- A rod-pump simulator based on the damped wave equation, which predicts the dynamometer cards at the surface and at the pump;
- Diagnosis of a measured card, pumping-unit kinematics, gearbox torque, and checks of the rods and the unit against their ratings;
- Inflow performance and nodal analysis, to find where a well actually operates.

It looks like this:

.. code-block:: python

    from rodlift import units
    from rodlift.pvt import BlackOil

    oil = BlackOil(api=30.0, gas_sg=0.7, gor=60.0)  # GOR in m³/m³
    state = oil.properties(pressure=15e6, temperature=units.degc_to_k(70.0))
    print(f"bubble point: {state.bubble_point / 1e6:.2f} MPa")

That prints 12.23 MPa as the bubble point. Everything goes in and comes out in SI units, and there are converters for oilfield units if your brain thinks in psi and barrels per day.

The part I'm proudest of, though, isn't a feature. It's the checking.

Every method in rodlift is implemented as published and checked against its source: the worked examples printed in the papers and books, other open-source packages where they have the same method, and physical identities that must hold no matter what. Fun fact I learned along the way: the sources don't always agree with each other. The same correlation sometimes shows up with different constants in one book and in another, and whoever writes it again picks one, often without saying which. The verification page_ lists every difference found and which version rodlift follows.

How close do these methods get to real wells? That's a different question, with a repository of its own: rodlift-well-study_ runs all 25 gradient correlations on the measured wells of two published papers, and anyone can clone it and run it again.

What's next? The next release, which I'm working on right now, adds a command-line program and a server for AI assistants, through the Model Context Protocol. The idea is simple: when you ask an assistant for the bubble point of an oil, it shouldn't make up a correlation from memory. It should call one that was checked.

If you work with artificial lift, teach it or study it, give it a try:

.. code-block:: console

    $ pip install rodlift

The documentation_ is in English and in Brazilian Portuguese, and the code is on GitHub. Issues, questions and complaints are welcome.

I will keep updating it here in more informal fashion about the next steps of this project.

.. _`Hot Space`: https://en.wikipedia.org/wiki/Hot_Space
.. _here: https://www.youtube.com/watch?v=a01QQZyl-_I
.. _rodlift: https://github.com/andrefellipe/rodlift
.. _page: https://rodlift.andrefellipelabs.com/latest/verification/
.. _documentation: https://rodlift.andrefellipelabs.com
.. _rodlift-well-study: https://github.com/andrefellipe/rodlift-well-study