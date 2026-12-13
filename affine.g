# Independent table of local powers using actual GAP permutations.
# Rows are indexed by n, sign, Frobenius exponent and power.
AffineCheck := function()
    local out,n,m,sg,j,t,h,pts,base,phi,alpha,val,i,v,w,row,k,act,elts;
    out:=OutputTextFile("affine.txt",false);
    SetPrintFormattingStatus(out,false);
    for n in [288,36] do
        m:=2016/n;
        if n=288 then
            pts:=[0..6];
            base:=List(pts,v->PermList(List(pts,x->(x+v) mod 7+1)));
        else
            alpha:=Z(8);
            if alpha^3<>alpha+alpha^0 then Error("field encoding"); fi;
            pts:=List([0..7],v->Sum([0..2],k->(QuoInt(v,2^k) mod 2)*alpha^k));
            base:=[];
            for v in pts do
                for i in [0..6] do
                    Add(base,PermList(List(pts,x->Position(pts,alpha^i*x+v))));
                od;
            od;
        fi;
        if Size(Group(base))<>m or Length(Set(base))<>m then Error("kernel"); fi;
        for sg in [0,1] do
            if sg=1 and n=36 then continue; fi;
            for j in [0..2] do
                if n=288 then
                    phi:=PermList(List(pts,x->((-1)^sg*2^j*x) mod 7+1));
                else
                    phi:=PermList(List(pts,x->Position(pts,x^(2^j))));
                fi;
                # GAP permutations act on the right. Apply phi then h.
                elts:=List(base,h->phi*h);
                for t in [0..42] do
                    row:=List(elts,w->Position(base,phi^(-t)*w^t)-1);
                    AppendTo(out,JoinStringsWithSeparator(Concatenation([n,sg,j,t],row)," "),"\n");
                od;
            od;
        od;
    od;
    CloseStream(out);
end;
AffineCheck();
QUIT;
