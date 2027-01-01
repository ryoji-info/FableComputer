# -*- coding: utf-8 -*-
"""kin8g.py (lane physics, Part VIII): kin8.py on the graphics card (PY_VENV, PyTorch with CUDA; only through common/with_gpu.py).
No equation is written again: the class is kin8.Arm8 itself.  What differs: new arrays are made on the card, .numpy() first brings an array back from it, and the random numbers come from the card's own generator
(so rows with noise are other draws than those of the processor).  The solution for temperature and drift, the potential and the reads stay in numpy (64 bit) as before.  Number format of the occupation numbers: 32 bit as in kin8, 64 bit if asked."""
import torch

torch.set_default_device("cuda")
_numpy = torch.Tensor.numpy
torch.Tensor.numpy = lambda s, *a, **k: _numpy(s.cpu() if s.is_cuda else s, *a, **k)
import kin8 as k8

torch.set_grad_enabled(False)


class Arm8g(k8.Arm8):
    def __init__(self, rows, seed=0, **kw):
        super().__init__(rows, seed=seed, **kw)
        if self.dtype != torch.float32:
            self.b1, self.b2, self.b3 = [torch.empty((self.B, self.N, self.npx, self.npy), dtype=self.dtype) for _ in range(3)]
        if self.noise:
            self.rng = torch.Generator(device="cuda").manual_seed(int(seed))


def free():
    torch.cuda.synchronize()
    torch.cuda.empty_cache()


def used():
    return torch.cuda.max_memory_allocated() / 2 ** 30
