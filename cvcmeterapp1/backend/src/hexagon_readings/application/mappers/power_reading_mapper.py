"""
Power Reading Mapper

Converts PowerReading domain model to PowerReadingDTO and vice versa.
"""

from ports.models import PowerReading
from hexagon_readings.application.dto.power_reading_dto import PowerReadingDTO


class PowerReadingMapper:
    """
    Maps between domain PowerReading model and application PowerReadingDTO.

    Provides bidirectional conversion to decouple the domain from
    external consumers.
    """

    @staticmethod
    def to_dto(domain_model: PowerReading) -> PowerReadingDTO:
        """
        Convert domain PowerReading to data transfer object.

        Args:
            domain_model: PowerReading domain model

        Returns:
            PowerReadingDTO with equivalent data
        """
        return PowerReadingDTO(
            sr=domain_model.sr,
            timestamp=domain_model.timestamp,
            profile=domain_model.profile,
            p_imported=domain_model.p_imported,
            q_imported=domain_model.q_imported,
            p_exported=domain_model.p_exported,
            q_exported=domain_model.q_exported,
        )

    @staticmethod
    def to_domain(dto: PowerReadingDTO) -> PowerReading:
        """
        Convert data transfer object to domain PowerReading.

        Args:
            dto: PowerReadingDTO

        Returns:
            PowerReading domain model with equivalent data
        """
        return PowerReading(
            sr=dto.sr,
            timestamp=dto.timestamp,
            profile=dto.profile,
            p_imported=dto.p_imported,
            q_imported=dto.q_imported,
            p_exported=dto.p_exported,
            q_exported=dto.q_exported,
        )

    @staticmethod
    def batch_to_dto(domain_models: list[PowerReading]) -> list[PowerReadingDTO]:
        """
        Convert batch of domain PowerReading models to DTOs.

        Args:
            domain_models: List of PowerReading domain models

        Returns:
            List of PowerReadingDTO objects
        """
        return [PowerReadingMapper.to_dto(model) for model in domain_models]

    @staticmethod
    def batch_to_domain(dtos: list[PowerReadingDTO]) -> list[PowerReading]:
        """
        Convert batch of DTOs to domain PowerReading models.

        Args:
            dtos: List of PowerReadingDTO objects

        Returns:
            List of PowerReading domain models
        """
        return [PowerReadingMapper.to_domain(dto) for dto in dtos]
