# -*- coding: utf-8 -*-
import os
import sys
import xbmc
import xbmcaddon
import xbmcvfs

if sys.version_info >= (2, 7):
    import json
else:
    import simplejson as json

# Import the common settings
from resources.lib.settings import log
from resources.lib.settings import Settings
from resources.lib.backend import TunesBackend

ADDON = xbmcaddon.Addon(id='service.tvtunes')
CWD = ADDON.getAddonInfo('path')
LIB_DIR = xbmcvfs.translatePath(os.path.join(CWD, 'resources', 'lib'))


# Consolidated Monitor class to handle settings changes and shutdown
class TvTunesMonitor(xbmc.Monitor):
    def onSettingsChanged(self):
        log("TvTunesMonitor: Notification of settings change received")
        Settings.reloadSettings()


##################################
# Main of the TvTunes Service
##################################
if __name__ == '__main__':
    log("Starting TvTunes Service %s" % ADDON.getAddonInfo('version'))
        
    # Check if the settings mean we want to reset the volume on startup
    startupVol = Settings.getStartupVolume()

    if startupVol < 0:
        log("TvTunesService: No Volume Change Required")
    else:
        log("TvTunesService: Setting volume to %s" % startupVol)
        xbmc.executebuiltin('SetVolume(%d)' % startupVol, True)

    # Create a single monitor instance to share across the service
    monitor = TvTunesMonitor()

    # Make sure the user wants to play themes
    if Settings.isThemePlayingEnabled():
        log("TvTunesService: Theme playing enabled")

        # Start looping to perform the TvTune theme operations (passing our monitor)
        main = TunesBackend(monitor)

        # Start the themes running
        main.runAsAService()

        del main
    else:
        log("TvTunesService: Theme playing disabled")
        
        # Keep the service running to watch for settings changes, exiting instantly on shutdown
        while not monitor.abortRequested():
            if monitor.waitForAbort(10):
                break

    del monitor
    log("TVTunes service stopped cleanly.")