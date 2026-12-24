#import <UIKit/UIKit.h>
extern "C" void SkmTitret(int tur)
{
    if (tur == 3) { UINotificationFeedbackGenerator *n = [UINotificationFeedbackGenerator new]; [n notificationOccurred:UINotificationFeedbackTypeSuccess]; return; }
    if (tur == 4) { UINotificationFeedbackGenerator *n = [UINotificationFeedbackGenerator new]; [n notificationOccurred:UINotificationFeedbackTypeError]; return; }
    UIImpactFeedbackStyle s = tur == 0 ? UIImpactFeedbackStyleLight : (tur == 1 ? UIImpactFeedbackStyleMedium : UIImpactFeedbackStyleHeavy);
    UIImpactFeedbackGenerator *g = [[UIImpactFeedbackGenerator alloc] initWithStyle:s]; [g impactOccurred];
}
