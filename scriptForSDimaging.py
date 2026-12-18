# ALMA Data Reduction Script

# SD Imaging
# Created using $Id: almaqa2csg.py,v 2.28 2026-11-19T15:26:19+00:00 dpetry Exp $

thesteps = []
step_title = {0: 'Define the calibrated datasets',
              1: 'Define the imaging parameters',
              2: 'Image the Science Target',
              3: 'Correct the brightness unit in the image header',
              4: 'Add Restoring Beam Header Information to the Science Image',
              5: 'Export images to fits'}

if 'applyonly' not in globals(): applyonly = False
try:
  print('List of steps to be executed ...'+str(mysteps))
  thesteps = mysteps
except:
  print('global variable mysteps not set.')
if (thesteps==[]):
  thesteps = range(0,len(step_title))
  print('Executing all steps: ', thesteps)

# The Python variable 'mysteps' will control which steps
# are executed when you start the script using
#   execfile('scriptForCalibration.py')
# e.g. setting
#   mysteps = [2,3,4]
# before starting the script will make the script execute
# only steps 2, 3, and 4
# Setting mysteps = [] will make it execute all steps.

if re.search('^6.7.4', '.'.join([str(i) for i in casalith.version()[:-1]])) == None:
  sys.exit('ERROR: PLEASE USE THE SAME VERSION OF CASA THAT YOU USED FOR GENERATING THE SCRIPT: 6.7.4')


# Define the calibrated datasets
mystep = 0
if(mystep in thesteps):
  casalog.post('Step '+str(mystep)+' '+step_title[mystep],'INFO')
  print('\nStep '+str(mystep)+' '+step_title[mystep])

  msNames = [ \
  'uid___A002_X131acd3_X6163.ms.cal', \
  'uid___A002_X132c330_X7394.ms.cal', \
  ]
  
  # Time on source
  # uid___A002_X131acd3_X6163.ms = 25.6 min
  # uid___A002_X132c330_X7394.ms = 27.5 min
  # Total = 53.1 min

# Define the imaging parameters
mystep = 1
if(mystep in thesteps):
  casalog.post('Step '+str(mystep)+' '+step_title[mystep],'INFO')
  print('\nStep '+str(mystep)+' '+step_title[mystep])

  # only the spectral windows listed below will be imaged
  spwIds = ['17', '19', '21', '23']
  
  blspwmap = {'17': '0', '19': '1', '21': '2', '23': '3'}
  
  myimagenames = {'17': '_sci.spw17.sd.cube.I.manual',
                  '19': '_sci.spw19.sd.cube.I.manual',
                  '21': '_sci.spw21.sd.cube.I.manual',
                  '23': '_sci.spw23.sd.cube.I.manual',
                  }
  
  myfields = {'2': 'I13484-6100',
              }
  
  mymaxsizes = {'2': 86.0,
                }
  

# Image the Science Target
mystep = 2
if(mystep in thesteps):
  casalog.post('Step '+str(mystep)+' '+step_title[mystep],'INFO')
  print('\nStep '+str(mystep)+' '+step_title[mystep])

  import os
  
  # the values below were calculated assuming fwhmfactor = 1.13
  
  theorybeam = {}
  theorybeam['17'] = 20.081073521408392 # mean freq = 289.9469131499312
  theorybeam['19'] = 19.956323662047925 # mean freq = 291.75941314993094
  theorybeam['21'] = 19.292306464353377 # mean freq = 301.8014093352386
  theorybeam['23'] = 19.177136162889905 # mean freq = 303.61390933523865
  
  # the values below were calculated assuming cell = theorybeam[spw]/9.0
  sfbeam = {}
  sfbeam['17'] = 22.467933625695874 # mean freq = 289.9469131499312
  sfbeam['19'] = 22.333695634366947 # mean freq = 291.75941314993094
  sfbeam['21'] = 21.610841358286375 # mean freq = 301.8014093352386
  sfbeam['23'] = 21.487228291492116 # mean freq = 303.61390933523865
  
  for myfieldid in myfields.keys():
  
    maxsize = mymaxsizes[myfieldid]
  
    for spw in spwIds:
  
      cell = theorybeam[spw]/9.0
      imsize = int(1.5*maxsize/cell)
  
      imsize += (imsize % 2)
  
      tsdimaging(infiles = msNames,
        field = myfields[myfieldid],
        spw = blspwmap[spw],
        mode = 'channel',
        outframe = 'lsrk',
        gridfunction = 'SF',
        convsupport = 6,
        phasecenter = int(myfieldid),
        imsize = imsize,
        cell = str(cell)+'arcsec',
        overwrite = True,
        outfile = myfields[myfieldid]+myimagenames[spw])
  
      os.system('mv '+myfields[myfieldid]+myimagenames[spw]+'.image '+myfields[myfieldid]+myimagenames[spw])
  
  

# Correct the brightness unit in the image header
mystep = 3
if(mystep in thesteps):
  casalog.post('Step '+str(mystep)+' '+step_title[mystep],'INFO')
  print('\nStep '+str(mystep)+' '+step_title[mystep])

  
  for myfieldid in myfields.keys():
  
    for spw in spwIds:
  
      imhead(imagename = myfields[myfieldid]+myimagenames[spw],
        mode = 'put',
        hdkey = 'bunit',
        hdvalue = 'Jy/beam')
  
  

# Add Restoring Beam Header Information to the Science Image
mystep = 4
if(mystep in thesteps):
  casalog.post('Step '+str(mystep)+' '+step_title[mystep],'INFO')
  print('\nStep '+str(mystep)+' '+step_title[mystep])

  
  for myfieldid in myfields.keys():
  
    for spw in spwIds:
  
      myia = iatool()
      myia.open(myfields[myfieldid]+myimagenames[spw])
      myia.setrestoringbeam(major = str(sfbeam[spw])+'arcsec', minor = str(sfbeam[spw])+'arcsec', pa = '0deg')
      myia.done()
  

# Export images to fits
mystep = 5
if(mystep in thesteps):
  casalog.post('Step '+str(mystep)+' '+step_title[mystep],'INFO')
  print('\nStep '+str(mystep)+' '+step_title[mystep])

  
  for myfieldid in myfields.keys():
  
    for spw in spwIds:
  
      exportfits(imagename = myfields[myfieldid]+myimagenames[spw],
        fitsimage = myfields[myfieldid]+myimagenames[spw]+'.fits')
  
  

