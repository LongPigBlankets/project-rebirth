"""Compare the outlet to all four installed manufacturing core receivers."""
from electronics_verify import verify, ROOT
if __name__=='__main__':
    verify(ROOT/'art_source/industrial_cores/large/manufacturing/robotics-automation',1.0,3.46)
