from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text

from ..database import get_db
from ..models import Interaction
from ..schemas import InteractionCreate, InteractionUpdate, InteractionOut

router = APIRouter(prefix="/interactions", tags=["interactions"])


@router.post("", response_model=InteractionOut)
def create_interaction(payload: InteractionCreate, db: Session = Depends(get_db)):
    """Log an interaction via the structured form."""
    interaction = Interaction(
        hcp_id=payload.hcp_id,
        rep_id=payload.rep_id,
        interaction_type=payload.interaction_type,
        interaction_datetime=payload.interaction_datetime,
        attendees=payload.attendees,
        topics_discussed=payload.topics_discussed,
        sentiment=payload.sentiment,
        outcomes=payload.outcomes,
        follow_up_actions=payload.follow_up_actions,
        source="form",
    )
    db.add(interaction)
    db.commit()
    db.refresh(interaction)

    for material_id in payload.material_ids:
        db.execute(
            text(
                "INSERT INTO interaction_materials (interaction_id, material_id) VALUES (:i, :m)"
            ),
            {"i": interaction.interaction_id, "m": material_id},
        )
    for sample_id in payload.sample_ids:
        db.execute(
            text(
                "INSERT INTO interaction_samples (interaction_id, sample_id, quantity) "
                "VALUES (:i, :s, 1)"
            ),
            {"i": interaction.interaction_id, "s": sample_id},
        )
    db.commit()
    return interaction


@router.get("/{interaction_id}", response_model=InteractionOut)
def get_interaction(interaction_id: int, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(
        Interaction.interaction_id == interaction_id
    ).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return interaction


@router.patch("/{interaction_id}", response_model=InteractionOut)
def update_interaction(
    interaction_id: int, payload: InteractionUpdate, db: Session = Depends(get_db)
):
    interaction = db.query(Interaction).filter(
        Interaction.interaction_id == interaction_id
    ).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(interaction, field, value)
    db.commit()
    db.refresh(interaction)
    return interaction


@router.get("", response_model=list[InteractionOut])
def list_interactions(hcp_id: int | None = None, db: Session = Depends(get_db)):
    q = db.query(Interaction)
    if hcp_id:
        q = q.filter(Interaction.hcp_id == hcp_id)
    return q.order_by(Interaction.interaction_datetime.desc()).all()
