# Run in a fresh directory with GAP -A -q -r -b --quitonbreak ../complements.g
# Some GAP installations keep the perfect-group library in their grp directory
# instead of the package PerfGrp. The first output line records which was used.
if LoadPackage("smallgrp")=fail then Error("SmallGrp is required"); fi;
if LoadPackage("perfgrp")=fail then
    if not IsBoundGlobal("NumberPerfectGroups") then
        Error("PerfGrp or the core library of perfect groups is required");
    fi;
    perfsource2016:="core library (grp/perf*.grp)";
else
    perfsource2016:=PackageInfo("perfgrp")[1].Version;
fi;
Print("GAP ",GAPInfo.Version," SmallGrp ",PackageInfo("smallgrp")[1].Version,
      " PerfGrp ",perfsource2016,"\n");
Print("SmallGroupsAvailable(2016) = ",SmallGroupsAvailable(2016),"\n");
for size2016 in DivisorsInt(2016) do
    if size2016>1 then
        for j2016 in [1..NumberPerfectGroups(size2016)] do
            perf2016:=PerfectGroup(IsPermGroup,size2016,j2016);
            Print("perfect ",size2016," ",j2016," exponent ",Exponent(perf2016),"\n");
            if 42 mod Exponent(perf2016)=0 then Error("perfect factor"); fi;
        od;
    fi;
od;
ExportComplements := function(n)
    local i,q,xs,out,write,p,k,c,z,values,phi,t,chars,ab;
    out:=OutputTextFile(Concatenation("q",String(n),".txt"),false);
    SetPrintFormattingStatus(out,false);
    write:=function(row) AppendTo(out,JoinStringsWithSeparator(row," "),"\n"); end;
    for i in [1..NrSmallGroups(n)] do
        q:=SmallGroup(n,i);
        if Exponent(q)<>6 then continue; fi;
        xs:=AsSSortedList(q);
        write([n,i]);
        for t in [0..5] do
            write(List(xs,x->PositionSorted(xs,x^t)-1));
        od;
        ab:=Size(q)/Size(DerivedSubgroup(q));
        for p in [2,3] do
            c:=CyclicGroup(p);
            z:=GeneratorsOfGroup(c)[1];
            values:=List([0..p-1],k->z^k);
            chars:=[List(xs,x->0)];
            for phi in GQuotients(q,c) do
                for k in [1..p-1] do
                    AddSet(chars,List(xs,x->Position(values,Image(phi,x)^k)-1));
                od;
            od;
            if Length(chars)<>p^PValuation(ab,p) then Error("missing character"); fi;
            write([Length(chars)]);
            for k in chars do write(k); od;
        od;
    od;
    CloseStream(out);
end;
ExportComplements(288);
ExportComplements(36);
QUIT;
