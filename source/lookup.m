#import <Foundation/Foundation.h>
#import <CoreServices/CoreServices.h>
extern DCSDictionaryRef DCSDictionaryCreate(CFURLRef url);
int main(int argc, char **argv) {
  @autoreleasepool {
    if(argc<2) return 2;
    NSURL *u=[NSURL fileURLWithPath:[NSString stringWithUTF8String:argv[1]] isDirectory:YES];
    DCSDictionaryRef d=DCSDictionaryCreate((__bridge CFURLRef)u);
    if(!d) return 3;
    char buf[4096];
    while (fgets(buf,sizeof buf,stdin)) @autoreleasepool {
      NSString *q=[[NSString stringWithUTF8String:buf] stringByTrimmingCharactersInSet:NSCharacterSet.whitespaceAndNewlineCharacterSet];
      NSString *s=CFBridgingRelease(DCSCopyTextDefinition(d,(__bridge CFStringRef)q,CFRangeMake(0,q.length)));
      printf("%s\t%s\n",q.UTF8String,s?[[s componentsSeparatedByCharactersInSet:NSCharacterSet.newlineCharacterSet] componentsJoinedByString:@" "].UTF8String:"");
    }
    CFRelease(d);
  }
  return 0;
}
