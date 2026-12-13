# In an empty output directory run gap -A -q -r -b --quitonbreak ../export.g > gap.log
if LoadPackage("smallgrp") = fail then Error("SmallGrp required"); fi;
Print("GAP ",GAPInfo.Version," SmallGrp ",PackageInfo("smallgrp")[1].Version,"\n");
Export42 := function(n)
    local i,g,xs,v,p,count,out,x,records,sq,deg,k,code,seen;
    out := OutputTextFile(Concatenation("order",String(n),".txt"),false);
    SetPrintFormattingStatus(out,false);
    count := 0;
    records := [];
    PrintTo(out,n," ",NrSmallGroups(n),"\n");
    for i in [1..NrSmallGroups(n)] do
        g := SmallGroup(n,i);
        if Exponent(g) <> 42 then continue; fi;
        count := count+1;
        xs := AsSSortedList(g);
        PrintTo(out,i," ",PositionSorted(xs,One(g)),"\n");
        for p in [21,28,36,14,24,2] do
            v := List(xs,x->PositionSorted(xs,x^p));
            PrintTo(out,JoinStringsWithSeparator(v," "),"\n");
        od;
        # v now contains the square map itself. Count each nonempty fibre
        # together with the order of its target, without primary coordinates.
        sq := Collected(v);
        code := Collected(List(sq,k->[Order(xs[k[1]]),k[2]]));
        Add(records,code);
    od;
    CloseStream(out);
    seen := Sum(Collected(records),k->k[2]*(k[2]-1)/2);
    Print(n," ",NrSmallGroups(n)," ",count," ",seen,"\n");
end;
for size42 in [42..2000] do
    if size42 mod 42=0 and IsSubset([2,3,7],Set(FactorsInt(size42))) then
        Export42(size42);
    fi;
od;
QUIT;
