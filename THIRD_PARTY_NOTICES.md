# Reuse acknowledgements

The local logging approach and Godot Logger error-capture pattern in
`scripts/debug_log.gd` were adapted from Price of Everything's
`price-of-everything-0.1/scripts/session_log.gd`. Its project skills also informed
the UI, save compatibility and debugging practices described in
`docs/reuse-assessment.md`.

The source repository provides the following license:

MIT License

Copyright (c) 2026 LongPigBlankets

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

### Swash and Cloud Lab

- [Swash by Zicore](https://github.com/Zicore/swash/tree/339d120f44c268ef43c3d9b30b94b7cc63fcadc8), [MIT](docs/licenses/Swash.txt). The swell component generator and phase packing in `scripts/swash.gd` adapt `src/ocean/longwaves.ts` to a southbound swell in Godot.
- [Cloud Lab by Lovis Odin](https://github.com/lovisdotio/cloud-lab/tree/ca81df11147cdfc32b9a65cac83fc8c7dc6e5ba3), [MIT](docs/licenses/Cloud-Lab.txt). The cloud lighting and volume integration in `shaders/cloud_volume.gdshaderinc` adapt the phase, extinction and multiple scattering model in `engine/trace.glsl` to the game's weather field.
