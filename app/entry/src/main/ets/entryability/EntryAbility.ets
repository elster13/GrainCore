import { AbilityConstant, ConfigurationConstant, UIAbility, Want } from '@kit.AbilityKit';
import { hilog } from '@kit.PerformanceAnalysisKit';
import { window } from '@kit.ArkUI';

const DOMAIN: number = 0x0000;

export default class EntryAbility extends UIAbility {
  onCreate(want: Want, launchParam: AbilityConstant.LaunchParam): void {
    this.context.getApplicationContext().setColorMode(ConfigurationConstant.ColorMode.COLOR_MODE_LIGHT);
    hilog.info(DOMAIN, 'GrainCore', 'EntryAbility onCreate');
  }

  onWindowStageCreate(windowStage: window.WindowStage): void {
    windowStage.loadContent('pages/Index', (err) => {
      if (err.code) {
        hilog.error(DOMAIN, 'GrainCore', 'loadContent failed: %{public}s', JSON.stringify(err));
        return;
      }
      windowStage.getMainWindowSync().setWindowBackgroundColor('#F6F8F6');
      hilog.info(DOMAIN, 'GrainCore', 'loadContent succeeded');
    });
  }

  onWindowStageDestroy(): void {
    hilog.info(DOMAIN, 'GrainCore', 'onWindowStageDestroy');
  }

  onForeground(): void {
    hilog.info(DOMAIN, 'GrainCore', 'onForeground');
  }

  onBackground(): void {
    hilog.info(DOMAIN, 'GrainCore', 'onBackground');
  }
}
