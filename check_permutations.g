# Check the 87 witnesses inside GAP by direct multiplication in the catalogue groups.
# Run in a directory containing the uncompressed file permutations.txt:
#   gzip -dc ../permutations.txt.gz > permutations.txt
#   gap -A -q -r -b --quitonbreak ../check_permutations.g
if LoadPackage("smallgrp") = fail then Error("SmallGrp required"); fi;
Verify42 := function()
    local stream,line,row,n,a,b,f,g,h,idx,t,x,seen;
    stream := InputTextFile("permutations.txt");
    seen := [];
    while true do
        line := ReadLine(stream);
        if line=fail then break; fi;
        row := List(SplitString(Chomp(line)," "),Int);
        n := row[1]; a := row[2]; b := row[3];
        f := row{[4..Length(row)]};
        if a>=b or SortedList(f)<>[1..n] then Error("bad permutation"); fi;
        g := AsSSortedList(SmallGroup(n,a));
        h := AsSSortedList(SmallGroup(n,b));
        for t in [0..41] do
            for x in [1..n] do
                idx := PositionSorted(g,g[x]^t);
                if h[f[idx]]<>h[f[x]]^t then Error("failed witness"); fi;
            od;
        od;
        AddSet(seen,[n,a,b]);
    od;
    CloseStream(stream);
    if Length(seen)<>87 then Error("unexpected number of pairs"); fi;
    Print(Length(seen)," distinct pairs verified directly in GAP at all 42 residues\n");
end;
Verify42();
QUIT;
