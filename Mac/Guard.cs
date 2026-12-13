// Test-only guard. Verify the direct start inside the copied player before game code.
// No targets, no IL edits and no calls to Steam. This is not part of the Jade plugin.
using System;
using System.IO;
using System.Collections.Generic;
using Mono.Cecil;
public static class Guard {
    public static IEnumerable<string> TargetDLLs { get { return new string[0]; } }
    public static void Patch(AssemblyDefinition unused) { throw new InvalidOperationException(); }
    public static void Initialize() {
        bool ok=false;
        try {
            var root=Environment.GetEnvironmentVariable("SILK_P2_ROOT");
            var here=Directory.GetCurrentDirectory();
            ok=root!=null && root.StartsWith("/private/tmp/silk-p2-") &&
                here==root && File.ReadAllText(Path.Combine(here,"steam_appid.txt"))=="1030300" &&
                Environment.GetEnvironmentVariable("HOME")==Path.Combine(root,"profile") &&
                Environment.GetEnvironmentVariable("CFFIXED_USER_HOME")==Path.Combine(root,"profile");
            if(ok) File.WriteAllText(Path.Combine(root,"BepInEx","cache","P2Launch.ok"),"verified");
            else Console.WriteLine("P2 unexpected directory");
        } finally {
            if(!ok) Environment.Exit(81);
        }
    }
}
