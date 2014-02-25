# BIAP5 - a streamlines converter

The first objective of this proposal is to add support to other streamlines format. The second objective is to be able to easily convert from one file format to another.

## Motivation

There are a couple of different formats for saving streamlines to a file. Currently, NiBabel only support one of them: [TRK](http://www.trackvis.org/docs/?subsect=fileformat) from [Trackvis](http://www.trackvis.org/). NiBabel could greatly benefit from supporting other formats: [TCK](http://www.brain.org.au/software/mrtrix/appendix/mrtrix.html#tracks) ([MRtrix](http://www.brain.org.au/software/mrtrix/)), [VTK](http://www.vtk.org/VTK/img/file-formats.pdf) ([Camino](http://cmic.cs.ucl.ac.uk/camino/), [MITK](http://www.mitk.org/)) and more. Moreover, being able to move from one format to another would be convenient. To ease the conversion, general formats from which inherit and common header fields would be necessary, similar to what NiBabel already has for neuroimages.

After implementing this proposal, users could load and use streamlines file like this:

    >>> import nibabel as nib
    >>> f = nib.streamlines.load('my_trk.trk', lazy_load=False)
    >>> type(f)
    nibabel.streamlines.trk.TrkFile
    >>> f.get_streamlines()
    [array([ [1, 1, 1],
             [2, 2, 2],
             [3, 3, 3] ]),
     array([ [4, 4, 4],
             [5, 5, 5] ])]
    >>> nib.streamlines.convert('my_trk.trk', 'my_tck.tck')
    >>> f2 = nib.streamlines.load('my_trk.tck', lazy_load=False)
    >>> type(f2)
    nibabel.streamlines.tck.TckFile
    >>> f2.get_streamlines()
    [array([ [1, 1, 1],
             [2, 2, 2],
             [3, 3, 3] ]),
     array([ [4, 4, 4],
             [5, 5, 5] ])]

Of course, similar functions will be available for 'scalars' (per point) and 'properties' (per streamline) as defined in the TrackVis format. A simple example to save three streamlines with no scalars nor properties would look like this:

    >>> import nibabel as nib
    >>> streamlines = [np.arange(1*3).reshape((1,3)),
                       np.arange(2*3).reshape((2,3)),
                       np.arange(5*3).reshape((5,3))]
    >>> data = nib.streamlines.create(streamlines, scalars=None, properties=None)
    >>> nib.streamlines.save(data, 'data1.trk', hdr=None) # Default TRK header will be used.

    >>> FA = nib.load('FA.nii')
    >>> nib.streamlines.save(data, 'data2.trk', hdr=FA) # Uses information of the FA to create a TRK header.

    >>> from nib.streamlines.header import VOXEL_ORDER, VOXEL_SIZES
    >>> hdr = nib.streamlines.trk.get_header()
    >>> hdr[VOXEL_ORDER] = "LAS"
    >>> hdr[VOXEL_SIZES] = (2,2,2)
    >>> nib.streamlines.save(data, 'data3.trk', hdr=hdr) # Uses hdr to create a TRK header.

## Overview
All code related to managing streamlines should be kept in a separate folder: ``nibabel.streamlines``. A first file, ``streamline_format.py``, would contain base classes acting as general interfaces from which new streamlines format will inherit. The general class ``StreamlineFile`` would look like this:

    class StreamlineFile:
        @staticmethod
        def get_magic_number():
            raise NotImplementedError()

        @staticmethod
        def is_correct_format(filename):
            raise NotImplementedError()

        def get_header(self):
            raise NotImplementedError()

        def get_streamlines(self):
            raise NotImplementedError()

        def get_scalars(self):
            raise NotImplementedError()

        def get_properties(self):
            raise NotImplementedError()

        @classmethod
        def load(cls, filename, lazy_load=True):
            raise NotImplementedError()

        def save(self, filename):
            raise NotImplementedError()

        def __iter__(self):
            raise NotImplementedError()

When inheriting from a base class, a specific streamline format class should know how to do its i/o, in particular how to iterate through the streamlines without loading the whole file into memory.

Once, the right interface is in place, the conversion part should be quite easy. Moreover, the conversion could be done without loading the input file entirely into memory thanks to generators. Actually, the convert version should looks like this::

    def convert(in_fileobj, out_filename):
        in_fileobj = nib.streamlines.load(in_fileobj, lazy_load=True)
        out_format = nib.streamlines.guess_format(out_filename)

        hdr = in_fileobj.get_header()
        streamlines = in_fileobj.get_streamlines()
        scalars = in_fileobj.get_scalars()
        properties = in_fileobj.get_properties()

        out_fileobj = out_format(hdr, streamlines, scalars, properties)
        nib.streamlines.save(out_fileobj, out_filename)

Of course, this implies some sort of general header compatible with every format.


## Issues

### Header
Like it is done in NiBabel, headers should be defined using the ``numpy.dtype`. This consists of a list of tuples, each one containing information (name, datatype and shape) about one field of the header. Once loaded, the header will acted as a dictionary using the name of each field as the key. Ideally, header of different formats would be the same, but it is not. To avoid manually writing each possible conversion between header formats, a general architecture should be put in place.

One solution is to define some sort of ``CommonHeader`` containing an enum of the most common field (i.e. NB_FIBERS, VOXEL_SIZES, DIMENSIONS, etc). Like that, instead of specifying a field's name in the header definition, the suited enum constant should be used if there is one, otherwise the name is hard coded to a string representing the field. It should be make clear, in the documentation of ``CommonHeader``, what is the expected value of a common field.

## Future Work
A first interesting subclass would be the ``DynamicStreamlineFile`` offering a way to append streamlines to an existing file when format permits it.