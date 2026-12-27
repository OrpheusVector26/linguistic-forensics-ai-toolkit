"""Minimal LIF SNN demo. Requires torch (optional). Educational only."""
def main():
    import torch
    v=torch.zeros(8); thr=1.0
    for step in range(5):
        v=v*0.9+torch.rand(8)*0.6; spikes=(v>=thr).float(); v=v*(1-spikes)
        print(step,spikes.tolist())
if __name__=="__main__": main()
