# ALMA Data Reduction Script

# Created using $Id: almaqa2csg.py,v 2.28 2026-11-19T15:26:19+00:00 dpetry Exp $

thesteps = []
step_title = {0: 'Import of the ASDM',
              1: 'listobs',
              2: 'A priori flagging',
              3: 'Generation of the Tsys cal table',
              4: 'Generation of the Sky cal table',
              5: 'Create caltable to convert the science target units from Kelvin to Jansky',
              6: 'Do initial flagging',
              7: 'Calibration of the data into Janskys',
              8: 'Correction of residual atmospheric features (sdatmcor)',
              9: 'Subtracting the baseline',
              10: 'Split and concatenation'}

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

if applyonly != True: es = aU.stuffForScienceDataReduction()

if re.search('^6.7.4', '.'.join([str(i) for i in casalith.version()[:-1]])) == None:
  sys.exit('ERROR: PLEASE USE THE SAME VERSION OF CASA THAT YOU USED FOR GENERATING THE SCRIPT: 6.7.4')


# CALIBRATE_AMPLI: 
#     field ids: ['']
# CALIBRATE_ATMOSPHERE: I13484-6100_OFF_0
#     field ids: [1]
# CALIBRATE_BANDPASS: 
#     field ids: ['']
# CALIBRATE_DIFFGAIN: 
#     field ids: ['']
# CALIBRATE_FLUX: 
#     field ids: ['']
# CALIBRATE_FOCUS: 
#     field ids: ['']
# CALIBRATE_PHASE: 
#     field ids: ['']
# CALIBRATE_POINTING: J1326-5256
#     field ids: [0]
# CALIBRATE_POLARIZATION: 
#     field ids: ['']
# OBSERVE_CHECK: 
#     field ids: ['']
# OBSERVE_TARGET: I13484-6100_OFF_0, I13484-6100
#     field ids: [1, 2]



# Import of the ASDM
mystep = 0
if(mystep in thesteps):
  casalog.post('Step '+str(mystep)+' '+step_title[mystep],'INFO')
  print('\nStep '+str(mystep)+' '+step_title[mystep])

  if os.path.exists('uid___A002_X131acd3_X6163.ms') == False:
    importasdm('uid___A002_X131acd3_X6163', asis='Antenna Station Receiver Source CalAtmosphere CalWVR CorrelatorMode SBSummary', bdfflags=True, lazy=False, process_caldevice=False, with_pointing_correction=True)

# listobs
mystep = 1
if(mystep in thesteps):
  casalog.post('Step '+str(mystep)+' '+step_title[mystep],'INFO')
  print('\nStep '+str(mystep)+' '+step_title[mystep])

  os.system('rm -rf uid___A002_X131acd3_X6163.ms.listobs')
  listobs(vis = 'uid___A002_X131acd3_X6163.ms',
    listfile = 'uid___A002_X131acd3_X6163.ms.listobs')
  
  if applyonly != True:
    aU.getTPSampling(vis = 'uid___A002_X131acd3_X6163.ms', showplot = True, plotfile = 'uid___A002_X131acd3_X6163.ms.sampling.png')
    for i in ['PM01', 'PM03', 'PM04']:
      aU.getTPSampling(vis = 'uid___A002_X131acd3_X6163.ms', antenna = i, showplot = True, plotfile = 'uid___A002_X131acd3_X6163.ms.sampling.'+i+'.png')

# A priori flagging
mystep = 2
if(mystep in thesteps):
  casalog.post('Step '+str(mystep)+' '+step_title[mystep],'INFO')
  print('\nStep '+str(mystep)+' '+step_title[mystep])

  
  flagcmd(vis = 'uid___A002_X131acd3_X6163.ms',
    inpmode = 'table',
    useapplied = True,
    action = 'plot',
    plotfile = 'uid___A002_X131acd3_X6163.ms.flagcmd.png')
  
  flagcmd(vis = 'uid___A002_X131acd3_X6163.ms',
    inpmode = 'table',
    useapplied = True,
    action = 'apply')
  

# Generation of the Tsys cal table
mystep = 3
if(mystep in thesteps):
  casalog.post('Step '+str(mystep)+' '+step_title[mystep],'INFO')
  print('\nStep '+str(mystep)+' '+step_title[mystep])

  os.system('rm -Rf uid___A002_X131acd3_X6163.ms.tsys')
  
  gencal(vis = 'uid___A002_X131acd3_X6163.ms',
    caltable = 'uid___A002_X131acd3_X6163.ms.tsys',
    caltype = 'tsys')
  
  plotbandpass(caltable='uid___A002_X131acd3_X6163.ms.tsys', overlay='time', 
    xaxis='freq', yaxis='amp', subplot=22, buildpdf=False, interactive=False,
    showatm=True,pwv='auto',chanrange='92.1875%',showfdm=True, 
    field='', figfile='uid___A002_X131acd3_X6163.ms.tsys.plots.overlayTime/uid___A002_X131acd3_X6163.ms.tsys') 
  
  if applyonly != True: es.checkCalTable('uid___A002_X131acd3_X6163.ms.tsys', msName='uid___A002_X131acd3_X6163.ms', interactive=False)
  

# Generation of the Sky cal table
mystep = 4
if(mystep in thesteps):
  casalog.post('Step '+str(mystep)+' '+step_title[mystep],'INFO')
  print('\nStep '+str(mystep)+' '+step_title[mystep])

  os.system('rm -Rf uid___A002_X131acd3_X6163.ms.sky')
  
  sdcal(infile = 'uid___A002_X131acd3_X6163.ms',
    outfile = 'uid___A002_X131acd3_X6163.ms.sky',
    calmode = 'ps')
  
  plotbandpass(caltable='uid___A002_X131acd3_X6163.ms.sky', overlay='time', 
    xaxis='freq', yaxis='amp', subplot=22, buildpdf=False, interactive=False,
    showatm=True,pwv='auto',chanrange='92.1875%',showfdm=True, 
    field='', figfile='uid___A002_X131acd3_X6163.ms.sky.plots.overlayTime/uid___A002_X131acd3_X6163.ms.sky') 
  
  if applyonly != True: es.checkCalTable('uid___A002_X131acd3_X6163.ms.sky', msName='uid___A002_X131acd3_X6163.ms', interactive=False)
  

# Create caltable to convert the science target units from Kelvin to Jansky
mystep = 5
if(mystep in thesteps):
  casalog.post('Step '+str(mystep)+' '+step_title[mystep],'INFO')
  print('\nStep '+str(mystep)+' '+step_title[mystep])

  gencal(vis='uid___A002_X131acd3_X6163.ms',
     caltype='jyperk',
     caltable='uid___A002_X131acd3_X6163.ms.jy',
     spw = '17,19,21,23')
  

# Do initial flagging
mystep = 6
if(mystep in thesteps):
  casalog.post('Step '+str(mystep)+' '+step_title[mystep],'INFO')
  print('\nStep '+str(mystep)+' '+step_title[mystep])

  flagdata(vis = 'uid___A002_X131acd3_X6163.ms',
    mode = 'manual',
    spw = '17:0~63;1984~2047,19:0~63;1984~2047,21:0~63;1984~2047,23:0~63;1984~2047')
  
  

# Calibration of the data into Janskys
mystep = 7
if(mystep in thesteps):
  casalog.post('Step '+str(mystep)+' '+step_title[mystep],'INFO')
  print('\nStep '+str(mystep)+' '+step_title[mystep])

  from casarecipes.almahelpers import tsysspwmap
  tsysmap = tsysspwmap(vis = 'uid___A002_X131acd3_X6163.ms', tsystable = 'uid___A002_X131acd3_X6163.ms.tsys', trim = False)
  
  offfields = ['0', '1', '1']
  
  for i in [2]:
    applycal(vis = 'uid___A002_X131acd3_X6163.ms',
      applymode = 'calflagstrict',
      spw = '17,19,21,23',
      field = str(i),
      gaintable = ['uid___A002_X131acd3_X6163.ms.tsys', 'uid___A002_X131acd3_X6163.ms.sky', 'uid___A002_X131acd3_X6163.ms.jy'],
      gainfield = ['nearest', offfields[i]],
      spwmap = tsysmap)
  
  if applyonly != True: es.SDcheckSpectra(msName='uid___A002_X131acd3_X6163.ms', spwIds='17,19,21,23', intent='OBSERVE_TARGET#ON_SOURCE', interactive=False)
  
  

# Correction of residual atmospheric features (sdatmcor)
mystep = 8
if(mystep in thesteps):
  casalog.post('Step '+str(mystep)+' '+step_title[mystep],'INFO')
  print('\nStep '+str(mystep)+' '+step_title[mystep])

  sdatmcor(infile = 'uid___A002_X131acd3_X6163.ms',
           datacolumn = 'corrected',
           outfile = 'uid___A002_X131acd3_X6163.ms.atmcor.atmtype1',
           overwrite = True,
           field = '2',
           intent = 'OBSERVE_TARGET#ON_SOURCE',
           outputspw = '17,19,21,23',
           gainfactor = 'uid___A002_X131acd3_X6163.ms.jy',
           atmtype=1)
  

# Subtracting the baseline
mystep = 9
if(mystep in thesteps):
  casalog.post('Step '+str(mystep)+' '+step_title[mystep],'INFO')
  print('\nStep '+str(mystep)+' '+step_title[mystep])

  os.system('rm -Rf uid___A002_X131acd3_X6163.ms.bl')
  
  sdbaseline(infile = 'uid___A002_X131acd3_X6163.ms.atmcor.atmtype1',
    datacolumn = 'data',
    spw = '17,19,21,23',
    maskmode = 'auto',
    thresh = 5.0,
    avg_limit = 4,
    blfunc = 'poly',
    order = 1,
    outfile = 'uid___A002_X131acd3_X6163.ms.bl')
  
  if applyonly != True: es.SDcheckSpectra(msName='uid___A002_X131acd3_X6163.ms.bl', spwIds='0,1,2,3', intent='OBSERVE_TARGET#ON_SOURCE', interactive=False)
  
  

# Split and concatenation
mystep = 10
if(mystep in thesteps):
  casalog.post('Step '+str(mystep)+' '+step_title[mystep],'INFO')
  print('\nStep '+str(mystep)+' '+step_title[mystep])

  os.system('rm -Rf uid___A002_X131acd3_X6163.ms.cal')
  
  os.system('cp -Rf uid___A002_X131acd3_X6163.ms.bl uid___A002_X131acd3_X6163.ms.cal')
  
  

