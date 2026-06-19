from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.core.security import get_current_user
from app.database import get_session
from app.models.movie import Movie
from app.schemas import MovieRead, MovieUpdate

router = APIRouter(prefix="/movies", tags=["movies"])


@router.get("", response_model=List[MovieRead])
def list_movies(
    page: int = 1,
    limit: int = 20,
    session: Session = Depends(get_session),
    current_user: str = Depends(get_current_user),
):
    offset = (page - 1) * limit
    return session.exec(select(Movie).offset(offset).limit(limit)).all()


@router.get("/{movie_id}", response_model=MovieRead)
def get_movie(
    movie_id: int,
    session: Session = Depends(get_session),
    current_user: str = Depends(get_current_user),
):
    movie = session.get(Movie, movie_id)
    if not movie:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found")
    return movie


@router.patch("/{movie_id}", response_model=MovieRead)
def update_movie(
    movie_id: int,
    payload: MovieUpdate,
    session: Session = Depends(get_session),
    current_user: str = Depends(get_current_user),
):
    movie = session.get(Movie, movie_id)
    if not movie:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found")

    update_data = payload.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(movie, key, value)

    session.add(movie)
    session.commit()
    session.refresh(movie)
    return movie


@router.delete("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_movie(
    movie_id: int,
    session: Session = Depends(get_session),
    current_user: str = Depends(get_current_user),
):
    movie = session.get(Movie, movie_id)
    if not movie:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found")
    session.delete(movie)
    session.commit()