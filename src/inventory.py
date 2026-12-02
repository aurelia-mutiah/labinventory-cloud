
"""Logika pengelolaan inventaris barang laboratorium."""

from uuid import uuid4

from src.storage import StorageError


VALID_CONDITIONS = (
    "Baik",
    "Rusak Ringan",
    "Rusak Berat",
)

REQUIRED_FIELDS = (
    "nama_barang",
    "kategori",
    "jumlah",
    "kondisi",
)


class InventoryError(Exception):
    """Exception dasar untuk aplikasi inventaris."""


class ValidationError(InventoryError):
    """Exception ketika data barang tidak valid."""


class BarangNotFoundError(InventoryError):
    """Exception ketika barang tidak ditemukan."""


class InventoryService:
    """Menangani operasi CRUD data inventaris."""

    def __init__(self, storage):
        self.storage = storage

    def validate_barang(self, data):
        """Memastikan seluruh atribut barang valid."""

        if not isinstance(data, dict):
            raise ValidationError(
                "Data barang harus berupa objek."
            )

        for field in REQUIRED_FIELDS:
            if field not in data:
                raise ValidationError(
                    f"Atribut {field} wajib diisi."
                )

        for field in ("nama_barang", "kategori"):
            value = data[field]

            if not isinstance(value, str) or not value.strip():
                raise ValidationError(
                    f"{field} harus berupa teks yang tidak kosong."
                )

        jumlah = data["jumlah"]

        if type(jumlah) is not int:
            raise ValidationError(
                "Jumlah barang harus berupa bilangan bulat."
            )

        if jumlah < 0:
            raise ValidationError(
                "Jumlah barang tidak boleh negatif."
            )

        if data["kondisi"] not in VALID_CONDITIONS:
            raise ValidationError(
                "Kondisi barang harus Baik, Rusak Ringan, "
                "atau Rusak Berat."
            )

        return {
            "nama_barang": data["nama_barang"].strip(),
            "kategori": data["kategori"].strip(),
            "jumlah": jumlah,
            "kondisi": data["kondisi"],
        }

    def validate_stored_inventory(self, barang_list):
        """Memastikan seluruh data penyimpanan valid."""

        if not isinstance(barang_list, list):
            raise StorageError(
                "Format penyimpanan harus berupa list."
            )

        existing_ids = set()

        for index, barang in enumerate(barang_list):
            if not isinstance(barang, dict):
                raise StorageError(
                    f"Data barang pada indeks {index} "
                    "harus berupa objek."
                )

            id_barang = barang.get("id_barang")

            if (
                not isinstance(id_barang, str)
                or not id_barang.strip()
                or id_barang != id_barang.strip()
            ):
                raise StorageError(
                    f"ID barang pada indeks {index} tidak valid."
                )

            if id_barang in existing_ids:
                raise StorageError(
                    f"Duplikasi ID barang pada indeks {index}."
                )

            existing_ids.add(id_barang)

            try:
                self.validate_barang(barang)
            except ValidationError as error:
                raise StorageError(
                    f"Data barang pada indeks {index} tidak valid."
                ) from error

        return barang_list

    def load_inventory(self):
        """Membaca dan memvalidasi data dari penyimpanan."""

        barang_list = self.storage.load()

        return self.validate_stored_inventory(barang_list)

    def save_inventory(self, barang_list):
        """Memvalidasi data sebelum menyimpannya."""

        self.validate_stored_inventory(barang_list)
        self.storage.save(barang_list)

    def create_barang(self, data):
        """Menambahkan barang baru ke penyimpanan."""

        validated_data = self.validate_barang(data)
        barang_list = self.load_inventory()

        existing_ids = {
            barang["id_barang"] for barang in barang_list
        }

        while True:
            id_barang = f"BRG-{uuid4().hex[:12].upper()}"

            if id_barang not in existing_ids:
                break

        barang_baru = {
            "id_barang": id_barang,
            **validated_data,
        }

        barang_list.append(barang_baru)
        self.save_inventory(barang_list)

        return barang_baru

    def get_all_barang(self):
        """Mengembalikan seluruh data barang."""

        return self.load_inventory()

    def get_barang_by_id(self, id_barang):
        """Mencari barang berdasarkan ID."""

        barang_list = self.load_inventory()

        for barang in barang_list:
            if barang["id_barang"] == id_barang:
                return barang

        raise BarangNotFoundError(
            f"Barang dengan ID {id_barang} tidak ditemukan."
        )

    def update_barang(self, id_barang, data):
        """Memperbarui data barang berdasarkan ID."""

        validated_data = self.validate_barang(data)
        barang_list = self.load_inventory()

        for index, barang in enumerate(barang_list):
            if barang["id_barang"] == id_barang:

                barang_baru = {
                    "id_barang": id_barang,
                    **validated_data,
                }

                barang_list[index] = barang_baru
                self.save_inventory(barang_list)

                return barang_baru

        raise BarangNotFoundError(
            f"Barang dengan ID {id_barang} tidak ditemukan."
        )

    def delete_barang(self, id_barang):
        """Menghapus barang berdasarkan ID."""

        barang_list = self.load_inventory()

        for index, barang in enumerate(barang_list):
            if barang["id_barang"] == id_barang:

                barang_dihapus = barang_list.pop(index)
                self.save_inventory(barang_list)

                return barang_dihapus

        raise BarangNotFoundError(
            f"Barang dengan ID {id_barang} tidak ditemukan."
        )
