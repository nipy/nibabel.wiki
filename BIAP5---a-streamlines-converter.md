
# BIAP5 - a streamlines converter

The first objective of this proposal is to add support to other streamlines format. The second objective is to be able to easily convert from one file format to another.

## Motivation

There are a couple of different formats for saving streamlines to a file. Currently, NiBabel only support one of them: [TRK](http://www.trackvis.org/docs/?subsect=fileformat) from [Trackvis](http://www.trackvis.org/). NiBabel could greatly benefit from supporting other formats: [TCK](http://www.brain.org.au/software/mrtrix/appendix/mrtrix.html#tracks) ([MRtrix](http://www.brain.org.au/software/mrtrix/)), [VTK](http://www.vtk.org/VTK/img/file-formats.pdf) ([Camino](http://cmic.cs.ucl.ac.uk/camino/), [MITK](http://www.mitk.org/)) and more. Moreover, being able to move from one format to another would be convenient. To ease the conversion, general formats from which inherit and common header fields would be necessary, similar to what NiBabel already has for neuroimages.

After implementing this proposal, users could load and use streamlines file like this:

    >>> f = nib.streamlines.load('my_trk.trk')
    >>> type(f)
    nibabel.streamlines.trk.TrkFile
    >>> f.get_points(as_generator=False)
    [array([ [1, 1, 1],
             [2, 2, 2],
             [3, 3, 3] ]),
     array([ [4, 4, 4],
             [5, 5, 5] ])]
    >>> nib.streamlines.convert('my_trk.trk', 'my_tck.tck')
    >>> f2 = nib.streamlines.load('my_trk.trk')
    >>> type(f2)
    nibabel.streamlines.tck.TckFile
    >>> f2.get_points(as_generator=False)
    [array([ [1, 1, 1],
             [2, 2, 2],
             [3, 3, 3] ]),
     array([ [4, 4, 4],
             [5, 5, 5] ])]

Of course, similar functions will be available for 'scalars' (per points) and 'properties' (per streamline) as defined in the TrackVis format.


## Overview
All content related to streamlines should be kept in a separated folder, in this case ``nibabel.streamlines``. A first file, ``streamline_format.py``, would contain base classes acting as general interfaces from which new streamlines format will inherit. The general class ``StreamlineFile`` would look like this:

    class StreamlineFile:
        @staticmethod
        def get_magic_number():
            raise NotImplementedError()

        @staticmethod
        def is_correct_format(filename):
            raise NotImplementedError()

        def get_header(self):
            raise NotImplementedError()

        def get_streamlines(self, as_generator=False):
            raise NotImplementedError()

        def get_scalars(self, as_generator=False):
            raise NotImplementedError()

        def get_properties(self, as_generator=False):
            raise NotImplementedError()

        @classmethod
        def load(cls, filename):
            raise NotImplementedError()

        def save(self, filename):
            raise NotImplementedError()

        def __iter__(self):
            raise NotImplementedError()

A first interesting subclass would be the ``DynamicStreamlineFile`` offering a way to append streamlines to an existing file when format permits it. So, when inheriting from a base class, a specific streamline format class should know how to do its i/o, in particular how to iterate through the streamlines without loading the whole file into memory.

Once, the right interface is in place, the conversion part should be quite easy. Moreover, the conversion could be done without loading the input file entirely into memory thanks to generators. Actually, the convert version should looks like this::

    def convert(in_fileobj, out_filename):
        in_fileobj = nib.streamlines.load(in_fileobj)
        out_format = nib.streamlines.guess_format(out_filename)

        hdr = in_fileobj.get_header()
        points = in_fileobj.get_points(as_generator=True)
        scalars = in_fileobj.get_scalars(as_generator=True)
        properties = in_fileobj.get_properties(as_generator=True)

        out_fileobj = out_format(hdr, points, scalars, properties)
        out_fileobj.save(out_filename)

Of course, this implies some sort of general header comptatible with every format.


## Issues

### Header
Like it is done in NiBabel, headers should be defined using the ``numpy.dtype`. This consists of a list of tuples, each one containing information (name, datatype and shape) about one field of the header. Once loaded, the header will acted as a dictionary using the name of each field as the key. Ideally, header of different formats should be the same, but it is not. To avoid manually writing each possible conversion between header formats, a general architecture should be put in place.

One solution is to declare some sort of ``CommonHeader`` containing an enum of the most common field (i.e. NB_FIBERS, VOXEL_SIZES, DIMENSIONS, etc). Like that, instead of specifying a field's name in the header definition, the suited enum constant should be used if there is one, otherwise the name is hard coded to a string representing the field. It should be make clear, in the documentation of ``CommonHeader``, what is the expected value of a common field.