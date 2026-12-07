"""Session filters use Africa/Gaborone by default (UTC+2)."""
from datetime import datetime,time
from zoneinfo import ZoneInfo
def _t(s):
    h,m=map(int,s.split(":")); return time(h,m)
def _inside(now,start,end):
    return start<=now<=end if start<=end else now>=start or now<=end
def session_status(moment:datetime,timezone="Africa/Gaborone",
                   active_windows=(("07:00","11:30"),("14:00","18:00")),
                   avoid_windows=(("23:50","00:20"),),preferred_weekdays=(1,2,3,4),
                   friday_cutoff="16:00"):
    local=moment.astimezone(ZoneInfo(timezone)); t=local.time().replace(tzinfo=None)
    avoid=any(_inside(t,_t(a),_t(b)) for a,b in avoid_windows)
    active=any(_inside(t,_t(a),_t(b)) for a,b in active_windows)
    friday_late=local.weekday()==4 and t>=_t(friday_cutoff)
    return {"allowed":bool(active and not avoid and not friday_late),
            "active_window":active,"avoided_window":avoid,
            "preferred_day":local.weekday() in preferred_weekdays,
            "friday_late":friday_late,"local_time":local.isoformat()}
def observation_anchor(moment,anchors=("05:30","14:00"),timezone="Africa/Gaborone"):
    return moment.astimezone(ZoneInfo(timezone)).strftime("%H:%M") in anchors
