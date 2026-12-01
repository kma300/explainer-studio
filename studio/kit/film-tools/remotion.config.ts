import {Config} from '@remotion/cli/config';
// GPU WebGL through ANGLE, and the installed Google Chrome in chrome-for-testing mode, because the
// downloaded headless shell's GPU process crashed on the Mac these films were built on.
Config.setChromiumOpenGlRenderer('angle');
Config.setBrowserExecutable('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome');
Config.setChromeMode('chrome-for-testing');
