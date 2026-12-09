# --- Package Import --- #
import h5py, fnmatch, re, tussock

# --- Main --- #
class FileWalker:
    regex = re.compile(r"mass|mz", re.IGNORECASE)

    def __init__(self, input_path, dset_path=None, mz_path=None):
        self.input_path = input_path
        self.dset_path = dset_path #change to data_s
        self.mz_path = mz_path # change to data_mz

    @staticmethod
    def find_spectra(file, pattern="signal", root_group=None):
        matches = []
        root = file if root_group is None else file[root_group]

        def spectre(name, obj):
            if isinstance(obj, h5py.Dataset):
                leaf = name.split("/")[-1]
                if fnmatch.fnmatch(leaf.lower(), pattern.lower()):
                    matches.append(obj.name.lstrip('/'))

        root.visititems(spectre)

        return matches

    def find_mz(self, file, root_group=None):
        matches = []
        root = file if root_group is None else file[root_group]

        def visitor(name, obj):
            if isinstance(obj, h5py.Dataset):
                leaf = name.split("/")[-1]
                if self.regex.fullmatch(leaf): #regex.search - search gives options
                    matches.append(obj.name.lstrip('/'))

        if type(root) == h5py.Dataset:
            raise ValueError("Warning: ensure root group is Group type, not Dataset")
        else:
            root.visititems(visitor)

            return matches

    def auto_get(self):
        with h5py.File(self.input_path, "r") as f:
            spectra = self.find_spectra(f)

            if not spectra:
                raise ValueError("No spectra found")

            if len(spectra) > 1:
                print(f"Warning multiple hits: {len(spectra)} using first...")

            self.dset_path = spectra[0]

            mz_paths = self.find_mz(f)

            if not mz_paths:
                raise ValueError("No mass dataset found")

            if len(mz_paths) > 1:
                print(f"Warning multiple hits: {len(mz_paths)} using first...")

            self.mz_path = mz_paths[0]

        return self.dset_path, self.mz_path

    def build_cube(self, output_path, **kwargs):
        return tussock.dask_cube(filepath=self.input_path,
                                 out_path=output_path,
                                 dset_path=self.dset_path,
                                 mz_path=self.mz_path,
                                 **kwargs)