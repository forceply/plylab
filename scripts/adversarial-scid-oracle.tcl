# Independently authored Tcl public interface adapter. Public command shape
# provenance: ForcePly ScidVault scripts/conformance/oracle.tcl (MIT).
# Used solely with an isolated official Scid executable, no linked code.
proc progressCallBack {args} {return}
proc run {} {
    global argv
    lassign $argv mode infile outfile
    if {$mode eq "create"} {
        set src [sc_base open PGN $infile]
        set dst [sc_base create SCID4 $outfile]
        sc_base copygames $src dbfilter $dst
        puts [sc_base numGames $dst]
        sc_base close $dst
        sc_base close $src
    } elseif {$mode eq "export"} {
        set db [sc_base open SCID4 $infile]
        set n [sc_base numGames $db]
        set f [open $outfile w]
        fconfigure $f -encoding utf-8 -translation lf
        for {set i 1} {$i <= $n} {incr i} {
            sc_game load $i
            puts $f [sc_game pgn -tags 1 -comments 1 -variations 1 -symbols 0 -markCodes 0 -width 99999]
            puts $f ""
        }
        close $f
        sc_base close $db
        puts $n
    } else {error "unsupported mode"}
}
if {[catch {run} err opts]} {
    puts stderr [dict get $opts -errorinfo]
    exit 1
}
exit 0
