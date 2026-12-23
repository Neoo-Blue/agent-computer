// The few things on a Mac that the control tool does not do. Build: clang -O2 -fobjc-arc hand.m -o hand -framework AppKit -framework Vision
// hand trim PNG WIDTH   cut the window shadow off and size the picture so that its points are the window's points
// hand ocr PNG          words on a picture, one per line: text \t x \t y \t w \t h
// hand type PID TEXT    keys into a program without bringing it to the front
// hand nudge [click]    move the pointer a little, as a person does to wake the screen
#import <AppKit/AppKit.h>
#import <Vision/Vision.h>
static CGImageRef picture(const char *p) {
    NSData *d = [NSData dataWithContentsOfFile:@(p)]; NSBitmapImageRep *r = d ? [NSBitmapImageRep imageRepWithData:d] : nil;
    if (!r) { printf("cannot read %s\n", p); exit(1); }
    return CGImageRetain(r.CGImage);
}
static CGContextRef draw(CGImageRef c, size_t w, size_t h) {
    CGColorSpaceRef s = CGColorSpaceCreateDeviceRGB(); CGContextRef x = CGBitmapContextCreate(NULL, w, h, 8, w * 4, s, kCGImageAlphaPremultipliedLast);
    CGContextSetInterpolationQuality(x, kCGInterpolationHigh); CGContextDrawImage(x, CGRectMake(0, 0, w, h), c); return x;
}
static void mouse(CGEventType k, CGPoint p) { CGEventRef e = CGEventCreateMouseEvent(NULL, k, p, kCGMouseButtonLeft); CGEventPost(kCGHIDEventTap, e); CFRelease(e); usleep(60000); }
static void line(NSString *s, CGRect b, double W, double H) { printf("%s\t%d\t%d\t%d\t%d\n", s.UTF8String, (int)(b.origin.x * W), (int)((1 - CGRectGetMaxY(b)) * H), (int)(b.size.width * W), (int)(b.size.height * H)); }
int main(int n, const char **a) { @autoreleasepool {
    NSString *c = n > 1 ? @(a[1]) : @"";
    if ([c isEqual:@"trim"] && n > 3) {
        CGImageRef im = picture(a[2]); size_t W = CGImageGetWidth(im), H = CGImageGetHeight(im); unsigned char *px = CGBitmapContextGetData(draw(im, W, H));
        #define SOLID(i, j) (px[((j) * W + (i)) * 4 + 3] > 250)
        size_t l = 0, r = W - 1, t = 0, b = H - 1;
        while (l < W / 2 && !SOLID(l, H / 2)) l++;
        while (r > W / 2 && !SOLID(r, H / 2)) r--;
        while (t < H / 2 && !SOLID(W / 2, t)) t++;
        while (b > H / 2 && !SOLID(W / 2, b)) b--;
        CGImageRef cut = CGImageCreateWithImageInRect(im, CGRectMake(l, t, r - l + 1, b - t + 1)); size_t w = atof(a[3]), h = round((double)w * CGImageGetHeight(cut) / CGImageGetWidth(cut));
        NSBitmapImageRep *o = [[NSBitmapImageRep alloc] initWithCGImage:CGBitmapContextCreateImage(draw(cut, w, h))];
        [[o representationUsingType:NSBitmapImageFileTypePNG properties:@{}] writeToFile:@(a[2]) atomically:YES];
    } else if ([c isEqual:@"ocr"] && n > 2) {
        CGImageRef im = picture(a[2]); double W = CGImageGetWidth(im), H = CGImageGetHeight(im); VNRecognizeTextRequest *q = [VNRecognizeTextRequest new];
        q.recognitionLevel = VNRequestTextRecognitionLevelAccurate; q.usesLanguageCorrection = NO; q.recognitionLanguages = @[@"en-US", @"zh-Hans"];
        [[[VNImageRequestHandler alloc] initWithCGImage:im options:@{}] performRequests:@[q] error:nil];
        for (VNRecognizedTextObservation *o in q.results) {
            VNRecognizedText *t = [o topCandidates:1].firstObject; if (!t || t.confidence < .3) continue;
            line(t.string, o.boundingBox, W, H); if (![t.string containsString:@" "]) continue;
            [t.string enumerateSubstringsInRange:NSMakeRange(0, t.string.length) options:NSStringEnumerationByWords usingBlock:^(NSString *s, NSRange r, NSRange e, BOOL *stop) { VNRectangleObservation *b = [t boundingBoxForRange:r error:nil]; if (b) line(s, b.boundingBox, W, H); }];
        }
    } else if ([c isEqual:@"type"] && n > 3) {
        NSString *s = @(a[3]);
        [s enumerateSubstringsInRange:NSMakeRange(0, s.length) options:NSStringEnumerationByComposedCharacterSequences usingBlock:^(NSString *ch, NSRange r, NSRange e, BOOL *stop) {
            UniChar u[16]; NSUInteger k = MIN(ch.length, 16); [ch getCharacters:u range:NSMakeRange(0, k)]; BOOL nl = [ch isEqual:@"\n"];
            for (int down = 1; down >= 0; down--) { CGEventRef v = CGEventCreateKeyboardEvent(NULL, nl ? 36 : 0, down); CGEventSetFlags(v, 0); if (!nl) CGEventKeyboardSetUnicodeString(v, k, u); CGEventPostToPid(atoi(a[2]), v); CFRelease(v); }
            usleep(6000);
        }];
    } else if ([c isEqual:@"nudge"]) {
        CGPoint p = CGEventGetLocation(CGEventCreate(NULL)); double d[] = {25, -25, 25, 0};
        for (int i = 0; i < 4; i++) mouse(kCGEventMouseMoved, CGPointMake(p.x + d[i], p.y));
        if (n > 2) { mouse(kCGEventLeftMouseDown, p); mouse(kCGEventLeftMouseUp, p); }
    } else { puts("hand trim|ocr|type|nudge"); return 2; }
} return 0; }
